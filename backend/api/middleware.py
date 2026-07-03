import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

class LogRequestsMiddleware(BaseHTTPMiddleware):
    """Simple API request timer logger middleware."""
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        # Log request time in development console
        print(f"[API ROUTE] {request.method} {request.url.path} processed in {process_time:.4f}s")
        return response
