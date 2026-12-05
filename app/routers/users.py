from typing import Annotated
from collections.abc import Sequence
import random

from fastapi import Cookie, FastAPI, Response, status, Depends, APIRouter, Request
from fastapi.exceptions import HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    hash_password,
    decode_access_token,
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


# UserModel dependency
from app.dependencies import (
    get_db_session,
    get_current_user,
    templates,
)

router = APIRouter()  # TODO(bader): prefix should be appended from main.py


@router.post("/login", tags=["users", "auth"])
def login_user(
    response: Response,
    user: UserLoginRequest,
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

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"username {user.username} not found",
    )


@router.post("/create", tags=["users", "auth"], name="register_user_api")
def create_user(
    user: UserCreateRequest,
    db_session: Annotated[Session, Depends(get_db_session)],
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
    # user is verified, and has unique relevant attributes, adding it to db:
    db_session.add(
        UserModel(
            username=user.username,
            email=user.email,
            hashed_password=hash_password(user.password),
        )
    )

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


@router.get("/login", tags=["users", "auth"])
def login_view(
    currentUser: Annotated[UserModel, Depends(get_current_user)],
    req: Request,
) -> HTMLResponse:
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
        context={"current_user": currentUser, "title": "User Register"},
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
                username=f"username_{i}",
                email=f"email_{i}",
                hashed_password=hash_password(f"secret_password_{i}"),
                role=random.choice(list(Role)),
            )
        )
