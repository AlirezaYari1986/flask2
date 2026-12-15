import csv
import inspect
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from app.services import auth, dashboard
from app.main import app


class ApiTests(unittest.TestCase):
    def enter_client(self):
        client = TestClient(app)
        client.__enter__()
        self.addCleanup(client.__exit__, None, None, None)
        return client

    def setUp(self):
        self.client = self.enter_client()
        user = {"userName": "test", "role": "User", "team": "NPO", "province": "Tehran"}
        lookup = patch("app.core.security.find_user", return_value=user)
        self.lookup = lookup.start()
        self.addCleanup(lookup.stop)
        self.client.headers["Authorization"] = "Bearer test"

    def test_inventory(self):
        routes = [r for r in app.routes if isinstance(r, APIRoute)]
        actual = {(r.path, method): r for r in routes for method in r.methods}
        self.assertEqual(len(routes), len(actual))
        with Path("route_inventory.csv").open(encoding="utf-8-sig") as source:
            for row in csv.DictReader(source):
                route = actual[row["path"], row["method"]]
                self.assertIn(row["target_router"], route.tags)
        self.assertEqual(len(app.openapi()["paths"]), len(routes))
        for route in routes:
            self.assertTrue(inspect.iscoroutinefunction(route.endpoint))
            if route.status_code == 501:
                self.assertEqual(self.client.post(route.path).status_code, 501)
                continue
            name = route.endpoint.__name__
            handlers = route.endpoint.__globals__["service"]
            original = getattr(handlers, name)
            self.assertTrue(inspect.iscoroutinefunction(original))
            with self.subTest(path=route.path), patch.object(handlers, name, autospec=True, return_value="ok") as mock:
                if route.path == "/download":
                    result = self.client.get("/download?fileType=test")
                elif "importedFile" in inspect.signature(original).parameters and name != "dt":
                    result = self.client.post(route.path, files={"file": ("sample.csv", b"a")})
                else:
                    result = self.client.post(route.path, json={
                        "userName": "test", "password": "test", "serviceName": "test",
                        "coordinate": [[1, 2], [3, 4], [5, 6]], "class": [], "requestID": "abc",
                        "SiteName": "demo", "siteName": "demo", "category": "test",
                        "initValue": False, "taskCheck": True
                    })
                self.assertEqual(result.status_code, 200, result.text)
                mock.assert_awaited_once()

    def test_login(self):
        self.assertEqual(self.client.post("/login", json={}).status_code, 422)
        with patch.object(auth, "loginRegister", return_value="token"):
            result = self.client.post("/login", json={"userName": "test", "password": "test"})
            self.assertEqual(result.json(), {"token": "token"})

    def test_files(self):
        async def read_upload(request, body, file):
            return (await file.read()).decode()

        with patch.object(dashboard, "dt", read_upload):
            result = self.client.post("/dashboard/dt", data={"serviceName": "importDTFile"},
                                      files={"file": ("data.csv", b"sample")})
            self.assertEqual(result.json(), "sample")
        self.assertEqual(self.client.get("/download?fileType=logExport").status_code, 422)
        self.assertEqual(self.client.get("/download?fileType=logExport&fileName=../x").status_code, 422)
        self.assertEqual(self.client.get("/download?fileType=logExport&fileName=missing").status_code, 404)
        self.client.headers.clear()
        self.assertEqual(self.client.post("/exportLog", json={}).status_code, 401)

    def test_role_check(self):
        self.lookup.return_value = {"userName": "test", "role": "unknown"}
        result = self.client.post("/ericsson/BaseLineCheck", json={"serviceName": "Create"})
        self.assertEqual(result.status_code, 403)
        self.lookup.return_value = None
        self.assertEqual(self.client.post("/exportLog", json={}).status_code, 401)

    def test_task(self):
        with patch("app.repositories.reports.Reports.tasks", return_value=[]) as tasks:
            result = self.client.post("/nokiaCmTaskSchedule", json={"taskCheck": True, "requestID": "abc"})
            self.assertEqual(result.status_code, 200)
            tasks.assert_awaited_once_with("abc")
            self.assertEqual(self.client.post("/nokiaCmTaskSchedule", json={"taskCheck": True}).status_code, 422)

    def test_service_awaits_repository(self):
        with patch("app.services.cm.createActionLog"), patch(
            "app.repositories.reports.Reports.aras_collections",
            return_value=["TehranArasData_20260101", "TehranArasData_20260202"]
        ) as collections:
            result = self.client.post("/cmDataDate", json={})
            self.assertEqual(result.json()["Aras"], "20260202")
            collections.assert_awaited_once()

    def test_download(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / "Export" / "Log"
            directory.mkdir(parents=True)
            (directory / "demo.csv").write_bytes(b"sample")
            with patch("app.services.exports.os.getcwd", return_value=root):
                result = self.client.get("/download?fileType=logExport&fileName=demo")
                self.assertEqual(result.content, b"sample")

class AsyncServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_log_writes_use_shared_client(self):
        from unittest.mock import AsyncMock
        from datetime import datetime
        from app.services.actionLog import createActionLog, updateActionLog

        collection = AsyncMock()
        collection.insert_one.return_value.inserted_id = "log-id"
        client = {"NPOUser": {"log": collection}}
        log_id = await createActionLog(client, datetime.now(), "demo", "test",
                                       "Tehran", "request", "127.0.0.1")
        self.assertEqual(log_id, "log-id")
        collection.insert_one.assert_awaited_once()
        await updateActionLog(client, log_id, "OK")
        collection.update_one.assert_awaited_once_with(
            {"_id": "log-id"}, {"$set": {"status": "OK"}}
        )

    async def test_login_runs_blocking_work_off_event_loop(self):
        from threading import get_ident
        from starlette.requests import Request

        loop_thread = get_ident()

        def login_worker(*args):
            self.assertNotEqual(get_ident(), loop_thread)
            return "token"

        request = Request({"type": "http", "headers": []})
        from app.utils.workers import offload
        self.assertTrue(inspect.iscoroutinefunction(auth.loginRegister))
        with patch.object(auth, "loginRegister", offload(login_worker)):
            response = await auth.login(request, {"userName": "demo", "password": "test"})
        self.assertEqual(response.status_code, 200)
