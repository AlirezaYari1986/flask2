"""Keep blocking libraries off the ASGI event loop."""
from functools import wraps
from inspect import iscoroutinefunction

from starlette.concurrency import run_in_threadpool


def offload(function):
    """Expose a synchronous operation as an awaitable using Starlette's shared pool."""
    if iscoroutinefunction(function):
        raise TypeError("Async operations must be awaited directly")

    @wraps(function)
    async def execute(*args, **kwargs):
        return await run_in_threadpool(function, *args, **kwargs)

    return execute
