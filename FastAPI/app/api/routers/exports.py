from app.schemas.exports import DownloadQuery
from app.services import exports as service
from typing import Annotated
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(tags=["exports"])


@router.get("/download")
async def download(query: Annotated[DownloadQuery, Query()]):
    try:
        return await service.download(query.model_dump(exclude_none=True))
    except KeyError as exc:
        raise HTTPException(422, f"Missing download parameter {exc.args[0]}") from exc
    except (FileNotFoundError, IndexError) as exc:
        raise HTTPException(404, "File not found") from exc
