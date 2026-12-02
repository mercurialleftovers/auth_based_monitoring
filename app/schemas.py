from fastapi import UploadFile
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.enums import (
    DeviceType,
    Department,
)


class Model(BaseModel):
    class Config:
        from_attributes = True


class UserLoginRequest(Model):
    username: str
    password: str


class UserLoginResponse(Model):
    username: str


class UserCreateRequest(Model):
    username: str
    email: str
    password: str


class UserCreateResponse(Model):
    username: str
    email: str


class AccessToken(Model):
    # userId: int
    username: str
    exp: datetime = datetime.utcnow() + timedelta(minutes=60)


class DeviceCreateRequest(Model):
    name: str
    tag: str
    category: DeviceType
    department: Department
    image: UploadFile | None = None


class DeviceCreateResponse(Model):
    name: str
    tag: str
    category: DeviceType
    department: Department
    has_image: bool = False


class Sample(Model):
    vibation: float
    temperature: float
