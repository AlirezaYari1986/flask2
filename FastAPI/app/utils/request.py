from fastapi import Request


def client_ip(request: Request) -> str:
    host = request.client.host if request.client else ""
    return request.headers.get("X-Forwarded-For", host).split(":")[0]
