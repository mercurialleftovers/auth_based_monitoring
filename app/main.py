from fastapi import Cookie, FastAPI, Response, status, Depends
from fastapi.staticfiles import StaticFiles

from app.routers import (
    users,
    devices,
    events,
    home,
)


from app.dependencies import templates


app = FastAPI(title="refactored monitoring system")

app.include_router(router=home.router)
app.include_router(router=users.router, prefix="/users")
app.include_router(router=devices.router, prefix="/devices")
app.include_router(router=events.router, prefix="/events")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
