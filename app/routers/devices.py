from typing import Annotated, Any, BinaryIO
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
    Role,
)

from app.constants import (
    WS_TIMEOUT,
    DIRS,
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


@router.post("/create", tags=["devices"], name="register_device_api")
def create_device(
    device: Annotated[DeviceCreateRequest, Form()],
    db_session: Annotated[Session, Depends(get_db_session)],
    user: Annotated[UserModel | None, Depends(get_current_user)] = None,
    image: Annotated[tuple[str, BinaryIO] | None, Depends(get_image_data)] = None,
) -> DeviceCreateResponse:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="no user is logged in, cannot create device",
        )
    print(f"{user.username} is trying to create deivce {device}")
    # checking if devicename exists already:
    device_name_search_query = select(DeviceModel).where(
        DeviceModel.name == device.name
    )
    device_name_found: DeviceModel | None = db_session.execute(
        device_name_search_query
    ).scalar_one_or_none()

    if device_name_found:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"device name {device.name} already exists",
        )

    # checking if device tag exists already:
    device_tag_search_query = select(DeviceModel).where(DeviceModel.tag == device.tag)
    device_tag_found: DeviceModel | None = db_session.execute(
        device_tag_search_query
    ).scalar_one_or_none()

    if device_tag_found:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"device tag {device.tag} not unique",
        )

    device_model = DeviceModel(
        name=device.name,
        tag=device.tag,
        department=device.department,
        category=device.category,
    )

    if image:  # image when it comes to the device should be named: f"{device.id}.{ext}"
        filename = f"{device_model.tag}.{image[0]}"
        filepath: str = f"{DIRS.DEFAULT_DEVICE_IMAGE_FOLDER}/{filename}"
        print(f"file address: {filepath}")
        with open(filepath, "wb") as fh:
            image[1].seek(0)
            fh.write(image[1].read())
            device_model.image_filename = filename

    db_session.add(device_model)
    # TODO(bader): I believe id's are assigned at the very last step, flushing, which happens after the route handler goes out of scope as per the dependency injection pattern (get_db_session)
    # TODO(bader): we can use tags, but they must then be like usernames, continuous, with no spaces, AND valid as filenames

    return DeviceCreateResponse(**device.model_dump())


@router.get("/register", name="register_device_view")
def register_device_view(
    req: Request,
    user: Annotated[UserModel | None, Depends(get_current_user)] = None,
):
    return templates.TemplateResponse(
        name="device_register.html",
        context={
            "title": "add a device",
            "departments": list(Department),
            "categories": list(DeviceType),
            "user": user,
        },
        request=req,
    )


@router.get("/profile/{tag}", tags=["devices", "authentication"])
def get_my_profile(
    currentUser: Annotated[UserModel, Depends(get_current_user)],
    db_session: Annotated[Session, Depends(get_db_session)],
    tag: str,
) -> DeviceCreateResponse:
    if not currentUser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="you are not logged in"
        )
    device_query = select(DeviceModel).where(DeviceModel.tag == tag)
    device: DeviceModel | None = db_session.execute(device_query).scalar_one_or_none()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"device {tag} does not exist",
        )
    return DeviceCreateResponse.from_orm(device)


@router.get("/all", tags=["devices", "authentication"], name="devices_view")
def get_all_devices(
    db_session: Annotated[Session, Depends(get_db_session)],
    req: Request,
    currentUser: Annotated[UserModel | None, Depends(get_current_user)] = None,
) -> HTMLResponse:
    if not currentUser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="you are not logged in"
        )
    # if currentUser.role != Role.ADMIN:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN, detail="you are not admin"
    #     )

    get_all_devices_query = select(DeviceModel)
    devices: Sequence[DeviceModel] = (
        db_session.execute(get_all_devices_query).scalars().all()
    )
    return templates.TemplateResponse(
        name="devices_view.html",
        context={"devices": devices, "title": "devices dashboard"},
        request=req,
    )


@router.get("/all_noauth", tags=["debug", "devices"])
def get_all_devices_noauth(
    db_session: Annotated[Session, Depends(get_db_session)],
):
    get_all_devices_query = select(DeviceModel)
    devices: Sequence[DeviceModel] = (
        db_session.execute(get_all_devices_query).scalars().all()
    )
    return devices


@router.get("/populate/{number}", tags=["debug", "devices"])
def populate_devices(
    number: int,
    db_session: Annotated[Session, Depends(get_db_session)],
):
    import random

    for i in range(number):
        db_session.add(
            DeviceModel(
                name=f"devicename_{i}",
                tag=f"device_tag_{i}",
                department=random.choice(list(Department)),
                category=random.choice(list(DeviceType)),
                # has_image=False,
            )
        )


@router.post("sample/submit", tags=["devices"])
def submit_sample(
    tag: str,
    sample: Sample,
    device: Annotated[DeviceModel | None, Depends(get_current_device)] = None,
    user: Annotated[UserModel | None, Depends(get_current_user)] = None,
):
    if not device:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"device with tag {tag} unknown.",
        )
    return device.name


# === WebSocket stuff ===

import asyncio

active_connections: list[WebSocket] = []
events: list[str] = []


@router.websocket("/sub")
async def user_subscribe(
    ws: WebSocket,
    user: Annotated[UserModel | None, Depends(get_current_user)] = None,
    # will http authentication work with websockets ? I mean an upgrade phase is invovled either way
):
    # the user/client (js+html) subscribes to this endpoint, hence not needing to receive anything from them
    # this is a one way trip, the ws endpoint sneding the client data, not vice versa
    if not user:
        print("user not in session")
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
    else:
        print(f"user in session, welcome {user.username}")

    await ws.accept()
    active_connections.append(ws)
    print(active_connections)
    try:
        while True:
            if bool(events):
                for connection in active_connections:
                    await connection.send_text(events.pop())
            else:
                await asyncio.sleep(WS_TIMEOUT)
    except WebSocketDisconnect:
        active_connections.remove(ws)


# TODO(bader): doing await get_event() is better than polling and waiting fot the events list to contain elements.


# @router.websocket("/sub2")
# async def user_subscribe_2(
#     ws: WebSocket, access_token: Annotated[str | None, Cookie()] = None
# ):
#     await ws.accept()
#     active_connections.append(ws)
#
#     # authentication:
#     decoded_access_token: AccessToken | None = decode_access_token(access_token)
#     if not decoded_access_token:
#         print("not logged in!")
#         return WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
#
#     print("user logged in!")
#
#     try:
#         while True:
#             print("ws disconnected")
#             if bool(events):
#                 for connection in active_connections:
#                     await connection.send_text(events.pop())
#             else:
#                 await asyncio.sleep(WS_TIMEOUT)
#     except WebSocketDisconnect:
#         active_connections.remove(ws)
#         print("ws disconnected")
#

# TODO(bader): doing await get_event() is better than polling and waiting fot the events list to contain elements.
