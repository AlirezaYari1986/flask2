from typing import Any, Literal, Union
from pydantic import BaseModel

from .common import Payload


class TaskStatus(BaseModel):
    taskCheck: Literal[True]
    requestID: str


class CreateTask(Payload):
    taskCheck: Literal[False]
    startDateTime: str
    folderName: str
    taskList: Any


class EricssonTask(CreateTask):
    reqType: Literal["3gpp", "gsm"]


class HuaweiTask(CreateTask):
    lteBackupType: Any


EricssonRequest = Union[TaskStatus, EricssonTask]
HuaweiRequest = Union[TaskStatus, HuaweiTask]
NokiaRequest = Union[TaskStatus, CreateTask]
