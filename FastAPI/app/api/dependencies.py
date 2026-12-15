from json import JSONDecodeError
from fastapi import HTTPException, Request
from pydantic import ValidationError
from starlette.datastructures import UploadFile
from app.schemas.common import ServiceBody
from app.utils.files import checked_upload


async def unavailable():
    raise HTTPException(501, "No implementation available for this inventory entry")


DT_SCHEMA = {"requestBody": {"required": True, "content": {
    "application/json": {"schema": ServiceBody.model_json_schema()},
    "multipart/form-data": {"schema": {
        "type": "object", "required": ["serviceName"],
        "properties": {"serviceName": {"type": "string"},
                       "file": {"type": "string", "format": "binary"}},
    }},
}}}


async def dt_payload(request: Request):
    async with request.form() as form:
        try:
            data = dict(form) if form else await request.json()
            body = ServiceBody.model_validate(data)
        except (ValidationError, JSONDecodeError) as exc:
            raise HTTPException(422, "Invalid dashboard payload") from exc
        file = form.get("file")
        if file is not None or body.serviceName == "importDTFile":
            if not isinstance(file, UploadFile):
                raise HTTPException(422, "Expected a file upload")
            checked_upload(file)
        yield body.model_dump(), file
