from pydantic import Field
from .common import Name, Payload


class RouteBody(Payload):
    coordinate: list = Field(min_length=3)
    classes: list = Field(alias="class")


class RouteKmlBody(Payload):
    requestID: Name
