from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from app.enums import Department, DeviceType, Role
from app.constants import (
    DIRS,
)

engine = create_engine("sqlite:///./app/database.db")
SessionLocal = sessionmaker(bind=engine)


class Model(DeclarativeBase):
    pass


class UserModel(Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    firstname: Mapped[str] = mapped_column()
    lastname: Mapped[str] = mapped_column()
    phone: Mapped[str] = mapped_column()
    hashed_password: Mapped[str] = mapped_column()
    role: Mapped[Role] = mapped_column()
    image_filename: Mapped[str | None] = mapped_column(default=None)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    @property
    def image_url(self):
        if self.image_filename:
            return DIRS.DEFAULT_USER_IMAGE_FOLDER_URL + "/" + self.image_filename
        return DIRS.DEFAULT_USER_IMAGE_URL

    def __repr__(self) -> str:
        return f"{self.username}, {self.email}, {self.image_filename = }, {self.hashed_password}"


class DeviceModel(Model):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    tag: Mapped[str] = mapped_column(unique=True, index=True)
    category: Mapped[DeviceType] = mapped_column()
    department: Mapped[Department] = mapped_column()
    # added_by: Mapped[UserModel] = relation(back_populates(UserModel.devices))
    # vibration_reference: Mapped[DeviceModel] = relation(back_populates())
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    image_filename: Mapped[str | None] = mapped_column(default=None)

    @property
    def image_url(self):
        if self.image_filename:
            return DIRS.DEFAULT_DEVICE_IMAGE_FOLDER_URL + "/" + self.image_filename
        return DIRS.DEFAULT_DEVICE_IMAGE_URL

    def __repr__(self) -> str:
        return f"{self.name}, a {self.category} @{self.department}"


# Model.metadata.drop_all(bind=engine)
Model.metadata.create_all(bind=engine)
