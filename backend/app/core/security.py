from datetime import datetime, timedelta, timezone
from typing import Any

from jose import ExpiredSignatureError, JWTError, jwt
from pwdlib import PasswordHash

from app.core.config import settings


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(
    subject: str | int,
    username: str,
    expires_delta: timedelta | None = None,
) -> str:
    expire = (
        datetime.now(timezone.utc)
        + (
            expires_delta
            if expires_delta
            else timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )
        )
    )

    payload = {
        "sub": str(subject),
        "username": username,
        "type": "access",
        "iat": datetime.now(timezone.utc),
        "exp": expire,
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    print("=" * 60)
    print("ACCESS TOKEN CREATED")
    print(payload)
    print("=" * 60)

    return token


def create_refresh_token(
    subject: str | int,
) -> str:
    expire = (
        datetime.now(timezone.utc)
        + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    )

    payload = {
        "sub": str(subject),
        "type": "refresh",
        "iat": datetime.now(timezone.utc),
        "exp": expire,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def decode_token(
    token: str,
    expected_type: str | None = None,
) -> dict[str, Any] | None:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

        print("=" * 60)
        print("JWT DECODE SUCCESS")
        print(payload)
        print("=" * 60)

        if (
            expected_type is not None
            and payload.get("type") != expected_type
        ):
            print("=" * 60)
            print("JWT ERROR: Invalid Token Type")
            print("Expected :", expected_type)
            print("Received :", payload.get("type"))
            print("=" * 60)

            return None

        return payload

    except ExpiredSignatureError:
        print("=" * 60)
        print("JWT ERROR: Token Expired")
        print("=" * 60)

        return None

    except JWTError as error:
        print("=" * 60)
        print("JWT ERROR")
        print(error)
        print("=" * 60)

        return None

    except Exception as error:
        print("=" * 60)
        print("UNKNOWN JWT ERROR")
        print(error)
        print("=" * 60)

        return None


def decode_access_token(
    token: str,
) -> dict[str, Any] | None:
    return decode_token(
        token,
        expected_type="access",
    )


def decode_refresh_token(
    token: str,
) -> dict[str, Any] | None:
    return decode_token(
        token,
        expected_type="refresh",
    )


def get_token_subject(
    token: str,
) -> str | None:
    payload = decode_access_token(token)

    if payload is None:
        return None

    return payload.get("sub")


def get_token_username(
    token: str,
) -> str | None:
    payload = decode_access_token(token)

    if payload is None:
        return None

    return payload.get("username")


def is_token_valid(
    token: str,
) -> bool:
    return decode_access_token(token) is not None


def create_token_pair(
    user,
) -> dict[str, str]:
    return {
        "access_token": create_access_token(
            subject=user.id,
            username=user.username,
        ),
        "refresh_token": create_refresh_token(
            subject=user.id,
        ),
        "token_type": "bearer",
    }