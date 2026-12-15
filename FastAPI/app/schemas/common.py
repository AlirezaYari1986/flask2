from typing import Annotated, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, AfterValidator


class Payload(BaseModel):
    # Existing services consume different sets of vendor-specific fields.
    model_config = ConfigDict(extra="allow")


class ServiceBody(Payload):
    serviceName: str = Field(min_length=1)


def safe_name(value: str) -> str:
    if value.rstrip(" .") == "" or any(c in value for c in "/\\:\x00"):
        raise ValueError("Expected a single file or directory name")
    return value


Name = Annotated[str, AfterValidator(safe_name)]



class ProvinceBody(Payload):
    provinceName: Optional[Union[str, list[str]]] = None
