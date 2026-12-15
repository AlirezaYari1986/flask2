from .common import Payload


class SiteImage(Payload):
    siteName: str


class CategoryImage(SiteImage):
    category: str
