import re
from collections.abc import Generator
from typing import Annotated

from fastapi import Cookie, Depends, UploadFile
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import (
    AccessToken,
    decode_access_token,
)
from app.models import (
    SessionLocal,
    UserModel,
)

templates = Jinja2Templates(
    directory="app/templates"  # TODO(bader): everything begins with *app*, since uvicorn runs app:main, making the cwd the parent of app
)  # when this will be imported from other modules down the hierarchy tree, will the address be relative to this module or to those respective modules
print(templates)


def get_db_session() -> Generator[Session]:
    """get a context managed Session object for the database session, it is 'yielded', meaning the second call
    to the function will cause the context to end, and the cleanup to begin, FastAPI knows how to deal with this
    form of dependency injection

    Args:
        None
    Returns:
        Generator[Session]
    """

    with SessionLocal() as session, session.begin():
        yield session


def get_image_data(
    image: UploadFile | None = None,
) -> tuple[str, bytes] | None:
    """extracts and returns the image file data (bytes) and extension, else None
    the DeviceModel should have a helper method to fetch the device relative address to be combined with url_folr('static', path={{relative_path_here}})
    Args:
        image:UploadFile | None
    Returns:
        Tuple[str, bytes] | None
    """
    # TODO(bader): since you extracted the extension using regex, use it to check if it is within acceptable constants.ACCEPTABLE_IMAGE_EXTENSIONS
    # TODO(bader): the user can upload any file name, use bytes-level file-type validation as well as size limits
    if image:
        print(type(image.file.read()))
        raw_regex = r"(\w+)\.([\w|\d]{3,10}$)"
        if (
            image.filename
        ):  # TODO(bader): how can there be an image file with no filename ?
            match = re.compile(raw_regex).search(image.filename)
            if match:
                _, extension = match.group(1, 2)
                print(f"the user uploaded {_}.{extension}")
                return (extension, image.file.read())

    return None


def get_current_user(
    db_session: Annotated[
        Session, Depends(get_db_session)
    ],  # TODO(bader): would fastapi knows to use the same instance of Session ?
    access_token: Annotated[str | None, Cookie()] = None,
) -> None | UserModel:
    """
    returns the current logged in used if the access_token exists and is verified, otherwise None
    Args:
         access_token: Annotated[str, Cookie()]
     Returns:
         UserModel if access_token is verified, otherwise None
    """
    if not access_token:
        return None

    decoded_token: AccessToken | None = decode_access_token(access_token)
    if not decoded_token:
        return None

    user: UserModel | None = db_session.execute(
        select(UserModel).where(UserModel.username == decoded_token.username)
    ).scalar_one_or_none()

    return user
