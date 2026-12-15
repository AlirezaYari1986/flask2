from pydantic import BaseModel, Field


class LoginBody(BaseModel):
    userName: str = Field(min_length=1)
    password: str = Field(min_length=1, repr=False, json_schema_extra={"format": "password"})
