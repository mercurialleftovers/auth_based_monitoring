from fastapi import Cookie, FastAPI, Response, status, Depends

from app.routers import (
    users,
    devices,
)


app = FastAPI(title="refactored monitoring system")
app.include_router(router=users.router, prefix="/users")
app.include_router(router=devices.router, prefix="/devices")
