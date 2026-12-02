from typing import Annotated
from collections.abc import Sequence
import random

from fastapi import Cookie, FastAPI, Response, status, Depends, APIRouter
from fastapi.exceptions import HTTPException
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
    get_db_session,
    UserModel,
)
from app.enums import (
    Role,
)


# UserModel dependency
def get_current_user(
    access_token: Annotated[str | None, Cookie()],
    db_session: Annotated[
        Session, Depends(get_db_session)
    ],  # TODO(bader): would fastapi knows to use the same instance of Session ?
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


router = APIRouter()  # TODO(bader): prefix should be appended from main.py


@router.post("/login", tags=["users", "authentication"])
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


@router.post("/create", tags=["users", "authentication"])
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

    # user is verified, and has unique relevant attributes, adding it to db:
    db_session.add(
        UserModel(
            username=user.username,
            email=user.email,
            hashed_password=hash_password(user.password),
        )
    )

    return UserCreateResponse(**user.model_dump())


@router.get("/profile", tags=["users", "authentication"])
def get_my_profile(
    currentUser: Annotated[UserModel, Depends(get_current_user)],
) -> UserCreateResponse:
    if not currentUser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="you are not logged in"
        )

    return UserCreateResponse.from_orm(currentUser)


@router.get("/all", tags=["debug", "users"])
def get_all_users(
    db_session: Annotated[Session, Depends(get_db_session)],
):
    get_all_users_query = select(UserModel)
    users: Sequence[UserModel] = db_session.execute(get_all_users_query).scalars().all()
    return users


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


@router.get("/cookie_exists", tags=["cookies_debug"])
def get_my_cookie(access_token: Annotated[str | None, Cookie()] = None):
    return {"cookie": access_token}


@router.get("/decode", tags=["cookies_debug"])
def decode_my_cookie(access_token: Annotated[str | None, Cookie()] = None):
    if access_token:
        return {"cookie": decode_access_token(access_token)}
    return {"cookie": access_token}
