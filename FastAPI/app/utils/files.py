import os
import json
from app.utils.workers import offload
import shutil
import pickle
from functools import lru_cache
from pathlib import Path
from fastapi import HTTPException
from fastapi.responses import FileResponse
from starlette.datastructures import UploadFile
from app.schemas.common import safe_name


@offload
def prepare_directories():
    for path in ("tempImport", "UploadedBackup/SiteData", "UploadedBackup/CellID",
                 "Export/Layer", "Export/Route", "Export/Kml", "Export/DtSiteData"):
        Path(path).mkdir(parents=True, exist_ok=True)


@offload
@lru_cache(maxsize=1)
def road_data():
    try:
        with open('GeoData/countryRoadData.alireza', 'rb') as source:
            return pickle.load(source)
    except FileNotFoundError:
        raise HTTPException(503, "Road data unavailable")


def checked_upload(file: UploadFile):
    try:
        safe_name(file.filename or "")
    except ValueError:
        raise HTTPException(422, "Invalid filename")
    return file


@offload
def save_upload(file: UploadFile, destination):
    with open(destination, "wb") as target:
        shutil.copyfileobj(file.file, target)


@offload
def send_from_directory(directory, filename):
    root = Path(directory).resolve()
    path = (root / filename).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise HTTPException(404, "File not found")
    return FileResponse(path)


@offload
def read_json(path):
    with open(path, encoding="utf-8") as source:
        return json.load(source)


@offload
def zip_folder(folder):
    import zipfile
    with zipfile.ZipFile(f"{folder}.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for root, _, files in os.walk(folder):
            for name in files:
                path = os.path.join(root, name)
                archive.write(path, os.path.relpath(path, folder))


make_dirs = offload(os.makedirs)
list_dir = offload(os.listdir)
exists = offload(os.path.exists)
is_file = offload(os.path.isfile)
remove_file = offload(os.remove)
rename_file = offload(os.rename)
remove_tree = offload(shutil.rmtree)
copy_file = offload(shutil.copyfile)
copy_with_metadata = offload(shutil.copy2)
make_archive = offload(shutil.make_archive)
encode_json = offload(json.dumps)
