import uuid
from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import create_access_token, hash_password, verify_password
from src.users.models import User
from src.users.otp_service import OTPService
from src.users.schemas import UserLoginRequest, UserRegisterRequest


class UserService:
    @staticmethod
    async def register_user(db: AsyncSession, payload: UserRegisterRequest) -> tuple[User, str]:
        # Validate username uniqueness
        stmt_username = select(User).where(User.username == payload.username)
        res_username = await db.execute(stmt_username)
        if res_username.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this username already exists",
            )

        # Validate email uniqueness
        stmt_email = select(User).where(User.email == payload.email)
        res_email = await db.execute(stmt_email)
        if res_email.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email already exists",
            )

        # Create user with hashed password
        new_user = User(
            full_name=payload.full_name,
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        # Issue JWT access token
        access_token = create_access_token(
            subject=str(new_user.id),
            extra_claims={"username": new_user.username, "email": new_user.email},
        )
        return new_user, access_token

    @staticmethod
    async def authenticate_user(db: AsyncSession, payload: UserLoginRequest) -> tuple[User, str]:
        # Query by lowercase username or email
        stmt = select(User).where(
            or_(
                User.username == payload.identifier,
                User.email == payload.identifier,
            )
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username/email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = create_access_token(
            subject=str(user.id),
            extra_claims={"username": user.username, "email": user.email},
        )
        return user, access_token

    @staticmethod
    async def search_users(
        db: AsyncSession,
        query: str,
        current_user_id: uuid.UUID,
        limit: int = 20,
    ) -> list[User]:
        clean_query = query.strip()
        if not clean_query:
            return []

        pattern = f"%{clean_query.lower()}%"
        # Trigram-accelerated ILIKE search on username, full_name, or email
        stmt = (
            select(User)
            .where(
                User.id != current_user_id,
                or_(
                    User.username.ilike(pattern),
                    User.full_name.ilike(f"%{clean_query}%"),
                    User.email.ilike(pattern),
                ),
            )
            .order_by(User.username.asc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def request_password_reset(db: AsyncSession, email: str) -> tuple[User, str]:
        """
        Finds user by registered email. If found, generates a 6-digit OTP and returns the user object and OTP.
        """
        stmt = select(User).where(func.lower(User.email) == email.lower())
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No registered account found with email '{email}'.",
            )

        # Generate and cache 6-digit OTP with 10-minute validity
        otp = OTPService.generate_and_store_otp(email=user.email, ttl_minutes=10)
        return user, otp

    @staticmethod
    def verify_password_reset_otp(email: str, otp: str) -> bool:
        """
        Verifies the 6-digit OTP for the given email.
        """
        is_valid = OTPService.verify_otp(email=email, otp=otp)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP. Please verify the code or request a new one.",
            )
        return True

    @staticmethod
    async def reset_password(db: AsyncSession, email: str, new_password: str) -> User:
        """
        Updates the user's password in the database after OTP verification.
        """
        if not OTPService.is_verified(email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP has not been verified for this email. Please verify OTP first before resetting password.",
            )

        stmt = select(User).where(func.lower(User.email) == email.lower())
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User account not found.",
            )

        # Update password hash
        user.password_hash = hash_password(new_password)
        await db.commit()
        await db.refresh(user)

        # Clean up OTP record
        OTPService.clear(email)
        return user
