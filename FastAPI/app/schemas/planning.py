from typing import Union

from .common import Payload, ProvinceBody


class RemoveSite(Payload):
    SiteName: Union[str, list[str]]


class LayerRequest(ProvinceBody):
    initValue: bool
