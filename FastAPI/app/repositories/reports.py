from fastapi import Request
from pymongo import AsyncMongoClient


class Reports:
    def __init__(self, client: AsyncMongoClient):
        self.client = client

    async def insert_task(self, task: dict):
        await self.client["NPOUser"]["TaskSchedule"].insert_one(task)

    async def tasks(self, request_id: str):
        return await self.client["NPOUser"]["TaskSchedule"].find(
            {"requestID": request_id}, {"_id": False}
        ).to_list(length=1)

    async def aras_collections(self):
        return await self.client["ArasData"].list_collection_names()

    async def handover_dates(self, vendor, technology):
        name = f"{vendor}{technology}HoSuccessAttemp"
        return await self.client["TH_OPT"][name].find(
            {}, {"_id": False, "DateKey": True}
        ).to_list()

    async def baseline_names(self):
        return await self.client["HuaweiBaseLineDiscrepancy"].list_collection_names()

    async def baseline_count(self, name, date):
        return await self.client["HuaweiBaseLineDiscrepancy"][name].count_documents(
            {"CMDate": date}
        )

    async def baseline(self, name, date):
        return await self.client["HuaweiBaseLineDiscrepancy"][name].find(
            {"CMDate": date}, {"_id": False}
        ).to_list()


def reports(request: Request) -> Reports:
    return Reports(request.app.state.mongo)
