from datetime import datetime
from enum import Enum
from sqlalchemy import String, Text, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"


class OSType(str, Enum):
    LINUX = "linux"
    WINDOWS = "windows"


class MachineStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"


class SudoLevel(str, Enum):
    NONE = "none"
    RESTRICTED = "restricted"
    FULL = "full"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(SQLEnum(UserRole), default=UserRole.USER)
    feishu_id: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    public_keys: Mapped[list["PublicKey"]] = relationship(
        "PublicKey", back_populates="user", cascade="all, delete-orphan"
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment", back_populates="user", cascade="all, delete-orphan"
    )


class PublicKey(Base):
    __tablename__ = "public_keys"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    key_content: Mapped[str] = mapped_column(Text)
    fingerprint: Mapped[str] = mapped_column(String(100), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="public_keys")


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    ip: Mapped[str] = mapped_column(String(45), unique=True, index=True)  # IPv6 support
    hostname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subnet: Mapped[str | None] = mapped_column(String(18), nullable=True)  # CIDR notation
    department: Mapped[str] = mapped_column(String(50), index=True)
    os_type: Mapped[OSType] = mapped_column(SQLEnum(OSType), default=OSType.LINUX)
    status: Mapped[MachineStatus] = mapped_column(
        SQLEnum(MachineStatus), default=MachineStatus.ACTIVE
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    ssh_port: Mapped[int] = mapped_column(default=22)
    admin_username: Mapped[str | None] = mapped_column(String(100), nullable=True)
    admin_password: Mapped[str | None] = mapped_column(Text, nullable=True)
    admin_private_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment", back_populates="machine", cascade="all, delete-orphan"
    )


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id", ondelete="CASCADE"))
    sudo_level: Mapped[SudoLevel] = mapped_column(SQLEnum(SudoLevel), default=SudoLevel.NONE)
    restricted_commands: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # JSON array of allowed commands
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="assignments")
    machine: Mapped["Machine"] = relationship("Machine", back_populates="assignments")
