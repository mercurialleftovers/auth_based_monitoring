from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from fastapi.exceptions import HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.dependencies import (
    get_current_user,
    get_db_session,
    templates,
)
from app.enums import (
    DeviceType,
)
from app.models import (
    DeviceModel,
    UserModel,
)

router = APIRouter()  # TODO(bader): prefix should be appended from main.py


@router.get("/", tags=["users", "authentication"])
def home_view(
    req: Request,
    db_session: Annotated[Session, Depends(get_db_session)],
    current_user: Annotated[UserModel | None, Depends(get_current_user)] = None,
) -> HTMLResponse:
    # if not current_user:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN, detail="user not logged in"
    #     )
    get_devices_query = select(DeviceModel)
    devices = db_session.execute(get_devices_query).scalars().all()
    get_categories_query = select(func.distinct(DeviceModel.category))
    categories = db_session.execute(get_categories_query).scalars().all()

    print(categories)

    return templates.TemplateResponse(
        name="home.html",
        context={
            "title": "home view",
            "user": current_user,
            "categories": categories,
            "devices": devices,
        },  # NOTE(bader): user may be None if not signed in, handle in template {% if user %}
        request=req,
    )
