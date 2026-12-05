from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.dependencies import (
    get_current_user,
    templates,
)
from app.models import (
    UserModel,
)

router = APIRouter()  # TODO(bader): prefix should be appended from main.py


@router.get("/", tags=["users", "authentication"])
def home_view(
    req: Request,
    user: Annotated[UserModel | None, Depends(get_current_user)] = None,
) -> HTMLResponse:
    return templates.TemplateResponse(
        name="home.html",
        context={
            "title": "home view",
            "user": user,
        },  # NOTE(bader): user may be None if not signed in, handle in template {% if user %}
        request=req,
    )
