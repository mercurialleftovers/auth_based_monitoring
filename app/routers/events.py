from typing import Annotated, Any
from collections.abc import Sequence

from fastapi import (
    status,
    Depends,
    APIRouter,
    WebSocket,
    WebSocketException,
    UploadFile,
    Form,
    Request,
)
from fastapi.exceptions import HTTPException
from fastapi.websockets import WebSocketDisconnect
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.schemas import (
    DeviceCreateRequest,
    DeviceCreateResponse,
    Sample,
)

from app.models import (
    DeviceModel,
    UserModel,
)

from app.enums import (
    Department,
    DeviceType,
)

from app.constants import (
    WS_TIMEOUT,
)


# from users import get_current_user  # dependency needed for session management
from app.routers.users import (
    get_current_user,
)  # dependency needed for session management

from app.dependencies import (
    get_current_user,
    get_image_data,
    get_db_session,
    templates,
)


def get_current_device(
    tag: str,
    db_session: Annotated[Session, Depends(get_db_session)],
) -> DeviceModel | None:
    """return a DeviceModel if the tag:str is supplied and exists in the database, otherwise None
    Args:
        tag: str
    Returns:
        DeviceModel | None
    """

    query_tag = select(DeviceModel).where(DeviceModel.tag == tag)
    device: DeviceModel | None = db_session.execute(query_tag).scalar_one_or_none()

    return device


router = APIRouter()  # TODO(bader): prefix should be appended from main.py


@router.get("/", tags=["devices"], name="events_view")
def events_view():
    pass
