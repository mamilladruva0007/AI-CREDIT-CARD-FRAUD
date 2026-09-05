from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
    )

    email: EmailStr

    username: str = Field(
        ...,
        min_length=3,
        max_length=100,
    )

    phone_number: str = Field(
        ...,
        min_length=10,
        max_length=20,
    )

    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
    )


class LoginRequest(BaseModel):
    identifier: str = Field(
        ...,
        min_length=3,
        max_length=255,
    )

    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
    )


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    username: str
    phone_number: str | None = None
    is_active: bool
    is_verified: bool

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: UserResponse


class RegisterResponse(BaseModel):
    id: int
    full_name: str
    email: str
    username: str
    phone_number: str | None = None
    is_active: bool
    is_verified: bool

    class Config:
        from_attributes = True