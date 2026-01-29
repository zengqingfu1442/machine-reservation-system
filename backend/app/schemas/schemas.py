from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.models import UserRole, OSType, MachineStatus, SudoLevel


# ============ User Schemas ============
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

    @field_validator("password")
    @classmethod
    def validate_password_byte_length(cls, v: str) -> str:
        # bcrypt has a 72-byte input limit; enforce on UTF-8 encoded length
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password is too long; must be at most 72 bytes when UTF-8 encoded")
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = Field(None, min_length=6)
    role: UserRole | None = None
    is_active: bool | None = None


class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    feishu_id: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserWithAssignments(UserResponse):
    assignments: list["AssignmentResponse"] = []


# ============ Token Schemas ============
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: int | None = None
    username: str | None = None
    role: UserRole | None = None


# ============ Public Key Schemas ============
class PublicKeyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    key_content: str

    @field_validator("key_content")
    @classmethod
    def validate_ssh_key(cls, v: str) -> str:
        v = v.strip()
        valid_prefixes = ("ssh-rsa", "ssh-ed25519", "ecdsa-sha2-nistp", "ssh-dss")
        if not any(v.startswith(prefix) for prefix in valid_prefixes):
            raise ValueError("Invalid SSH public key format")
        return v


class PublicKeyCreate(PublicKeyBase):
    pass


class PublicKeyResponse(PublicKeyBase):
    id: int
    user_id: int
    fingerprint: str
    created_at: datetime

    class Config:
        from_attributes = True


# ============ Machine Schemas ============
class MachineBase(BaseModel):
    ip: str = Field(..., pattern=r"^[\d.:a-fA-F]+$")
    hostname: str | None = None
    subnet: str | None = None
    department: str = Field(..., min_length=1, max_length=50)
    os_type: OSType = OSType.LINUX
    ssh_port: int = Field(default=22, ge=1, le=65535)
    description: str | None = None
    admin_username: str | None = None
    admin_password: str | None = None
    admin_private_key: str | None = None


class MachineCreate(MachineBase):
    @field_validator('admin_password', 'admin_private_key')
    @classmethod
    def validate_admin_creds(cls, v, info):
        # Validation will be handled at model level; allow nullable here
        return v


class MachineUpdate(BaseModel):
    hostname: str | None = None
    subnet: str | None = None
    department: str | None = Field(None, min_length=1, max_length=50)
    os_type: OSType | None = None
    status: MachineStatus | None = None
    ssh_port: int | None = Field(None, ge=1, le=65535)
    description: str | None = None
    admin_username: str | None = None
    admin_password: str | None = None
    admin_private_key: str | None = None


class MachineResponse(MachineBase):
    id: int
    status: MachineStatus
    created_at: datetime
    updated_at: datetime
    admin_username: str | None = None

    class Config:
        from_attributes = True


class MachineWithAssignments(MachineResponse):
    assignments: list["AssignmentResponse"] = []


# ============ Assignment Schemas ============
class AssignmentBase(BaseModel):
    user_id: int
    machine_id: int
    sudo_level: SudoLevel = SudoLevel.NONE
    restricted_commands: str | None = None  # JSON string of allowed commands


class AssignmentCreate(AssignmentBase):
    pass


class AssignmentUpdate(BaseModel):
    sudo_level: SudoLevel | None = None
    restricted_commands: str | None = None
    is_active: bool | None = None


class AssignmentResponse(AssignmentBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AssignmentWithDetails(AssignmentResponse):
    user: UserResponse | None = None
    machine: MachineResponse | None = None


# ============ Bulk Import Schemas ============
class BulkImportResult(BaseModel):
    total: int
    success: int
    failed: int
    errors: list[str] = []


# ============ Feishu OAuth Schemas ============
class FeishuAuthURL(BaseModel):
    auth_url: str


class FeishuCallback(BaseModel):
    code: str
    state: str | None = None


# Update forward references
UserWithAssignments.model_rebuild()
MachineWithAssignments.model_rebuild()
AssignmentWithDetails.model_rebuild()
