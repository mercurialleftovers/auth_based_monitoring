from fastapi import UploadFile
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.enums import (
    DeviceType,
    Department,
    Role,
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
    firstname: str
    lastname: str
    phone: str
    email: str
    password: str
    role: Role


class UserCreateResponse(Model):
    username: str
    email: str
    role: Role


class AccessToken(Model):
    username: str
    exp: datetime = datetime.utcnow() + timedelta(days=7)


class DeviceCreateRequest(Model):
    name: str
    tag: str
    category: DeviceType
    department: Department
    # image: UploadFile | None = None
    # until I move from json to mutlipart/form-data
    # also, image uploads are done independently through a dependency

    def __repr__(self) -> str:
        return f"{self.name}, a {self.category} @ {self.department}"


class DeviceCreateResponse(Model):
    name: str
    tag: str
    category: DeviceType
    department: Department
    has_image: bool = False


class Sample(Model):
    vibation: float
    temperature: float
