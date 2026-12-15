from typing import Optional
from pydantic import BaseModel
from .common import Name


class DownloadQuery(BaseModel):
    fileType: Name
    folderName: Optional[Name] = None
    fileName: Optional[Name] = None
    kmlType: Optional[Name] = None
    vendorName: Optional[Name] = None
    cmDate: Optional[Name] = None
    moName: Optional[Name] = None
    provinceName: Optional[Name] = None
