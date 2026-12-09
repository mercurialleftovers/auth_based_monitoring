from typing import Annotated, BinaryIO
from collections.abc import Sequence
import random

from fastapi import (
    Cookie,
    FastAPI,
    Response,
    status,
    Depends,
    APIRouter,
    Request,
    Form,
    UploadFile,
)
from fastapi.exceptions import HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.schemas import (
    AccessToken,
    UserCreateRequest,
    UserCreateResponse,
    UserLoginRequest,
    UserLoginResponse,
)

from app.models import (
    UserModel,
)
from app.enums import (
    Role,
)


from app.dependencies import (
    get_db_session,
    get_current_user,
    get_image_data,
    templates,
)

from app.constants import (
    DIRS,
    ROLE_EMOJIS,
)

router = APIRouter()  # TODO(bader): prefix should be appended from main.py


@router.post("/login", tags=["users", "auth"], name="user_login_api")
def login_user(
    response: Response,
    user: Annotated[UserLoginRequest, Form()],
    db_session: Annotated[Session, Depends(get_db_session)],
) -> UserLoginResponse:
    # fetchgin user from db
    user_search_query = select(UserModel).where(UserModel.username == user.username)
    user_found: UserModel | None = db_session.execute(
        user_search_query
    ).scalar_one_or_none()

    if user_found:
        password_valid: bool = verify_password(
            user.password, user_found.hashed_password
        )

        if password_valid:
            # here create an access token, put it in a cookie:
            response.set_cookie(
                "access_token",
                create_access_token(AccessToken(username=user.username).model_dump()),
            )
            return UserLoginResponse.from_orm(user_found)
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"password for {user.username} is wrong",
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"user '{user.username}' not found ",
        )

    return UserLoginResponse.from_orm(user_found)


@router.post("/create", tags=["users", "auth"], name="register_user_api")
def create_user(
    user: Annotated[UserCreateRequest, Form()],
    db_session: Annotated[Session, Depends(get_db_session)],
    image: Annotated[tuple[str, BinaryIO] | None, Depends(get_image_data)] = None,
) -> UserCreateResponse:
    # checking if username exists already:
    user_search_query = select(UserModel).where(UserModel.username == user.username)
    user_found: UserModel | None = db_session.execute(
        user_search_query
    ).scalar_one_or_none()
    if user_found:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=f"user {user.username} exists"
        )

    # checking if email exists already:
    email_search_query = select(UserModel).where(UserModel.email == user.email)
    email_found: UserModel | None = db_session.execute(
        email_search_query
    ).scalar_one_or_none()
    if email_found:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"user with email {user.email} exists",
        )

    # checking if user wants to be admin, meanwhile there is an admin
    admin_search_query = select(UserModel).where(UserModel.role == Role.ADMIN)
    admin_found: UserModel | None = db_session.execute(
        admin_search_query
    ).scalar_one_or_none()
    if admin_found:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="there can only be one admin! and it's not you.",
        )

    # user is the pydantic model
    # UserModel is the sqlalchemy model (DeclarativeBase)
    # TODO(bader): come back to this please
    # method 1: (semi-manual), NOTE: this errors out, as extra fields in the pydantic model don't exist in sqlalchemy model
    # user_model: UserModel = UserModel(
    #     **{**user.model_dump(), "hashed_password": hash_password(user.password)}
    # )

    # method 2: (manual): works, I just want a more maintainable version (method 1)
    user_model: UserModel = UserModel(
        username=user.username,
        email=user.email,
        firstname=user.firstname,
        lastname=user.lastname,
        phone=user.phone,
        role=user.role,
        hashed_password=hash_password(user.password),
    )

    if image:
        # saving the image in the right folder:
        image_filepath: str = (
            DIRS.DEFAULT_USER_IMAGE_FOLDER + f"/{user.username}.{image[0]}"
        )
        print(image_filepath)
        with open(image_filepath, "wb") as fh:
            image[1].seek(0)
            fh.write(image[1].read())
            user_model.image_filename = f"{user.username}.{image[0]}"

    db_session.add(user_model)
    return UserCreateResponse(**user.model_dump())


@router.get("/profile", tags=["users", "auth"])
def get_my_profile(
    currentUser: Annotated[UserModel, Depends(get_current_user)],
) -> UserCreateResponse:
    if not currentUser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="you are not logged in"
        )

    return UserCreateResponse.from_orm(currentUser)


@router.get("/login", tags=["users", "auth"], name="user_login_view")
def login_view(
    currentUser: Annotated[UserModel, Depends(get_current_user)],
    req: Request,
) -> HTMLResponse:
    if currentUser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="user already logged in, log out first;",
        )  # TODO(bader): the login button is not supposed to be rendered when the user is logged in, maybe a redirect response is more befitting
    return templates.TemplateResponse(
        name="user_login.html",
        request=req,
        context={"current_user": currentUser, "title": "User Login"},
    )


@router.get("/register", tags=["users", "auth"], name="register_user_view")
def register_view(
    currentUser: Annotated[UserModel, Depends(get_current_user)],
    req: Request,
) -> HTMLResponse:
    return templates.TemplateResponse(
        name="user_register.html",
        request=req,
        context={
            "current_user": currentUser,
            "title": "User Register",
            "roles": list(Role),
            "emojis": ROLE_EMOJIS,
        },
    )


@router.get("/all", tags=["users", "auth"], name="users_view")
def get_all_users(
    db_session: Annotated[Session, Depends(get_db_session)],
    req: Request,
    user: Annotated[UserModel | None, Depends(get_current_user)] = None,
) -> HTMLResponse:
    if not user or not user.role == Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="you are not an admin."
        )

    get_all_users_query = select(UserModel)
    users: Sequence[UserModel] = db_session.execute(get_all_users_query).scalars().all()
    return templates.TemplateResponse(
        name="users_view.html",
        request=req,
        context={"users": users, "title": "users dashboard"},
    )


@router.get("/populate/{number}", tags=["debug", "users"])
def populate_users(
    number: int,
    db_session: Annotated[Session, Depends(get_db_session)],
):
    for i in range(number):
        db_session.add(
            UserModel(
                username=f"u_{i}",
                firstname=f"firstname_{i}",
                lastname=f"lastname_{i}",
                phone=f"phone_{i}",
                email=f"e_{i}",
                hashed_password=hash_password(f"p_{i}"),
                role=random.choice(list(Role)),
            )
        )
