from sqlalchemy import create_engine
from sqlalchemy.orm import Session, Mapped, mapped_column, sessionmaker, DeclarativeBase
from app.enums import Role, DeviceType


engine = create_engine("sqlite:///./database.db")
SessionLocal = sessionmaker(bind=engine)


def get_db_session():
    with SessionLocal() as session, session.begin():
        yield session


class Model(DeclarativeBase):
    pass


class UserModel(Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str] = mapped_column()
    role: Mapped[Role] = mapped_column()
    # created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class DeviceModel(Model):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    tag: Mapped[str] = mapped_column(unique=True, index=True)
    category: Mapped[DeviceType] = mapped_column()
    # added_by: Mapped[UserModel] = relation(back_populates(UserModel.devices))
    # created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


# Model.metadata.drop_all(bind=engine)
Model.metadata.create_all(bind=engine)
