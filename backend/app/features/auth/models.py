from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
import uuid

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    user_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    tenant_id: Mapped[str] = mapped_column(nullable=False)

class Organization(Base):
    __tablename__ = "organizations"
    org_id: Mapped[str] = mapped_column(primary_key=True)
    org_name: Mapped[str] = mapped_column(unique=True, nullable=False)
    tenant_id: Mapped[str] = mapped_column(nullable=False)
