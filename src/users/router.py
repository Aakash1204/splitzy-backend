from typing import Annotated
from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import get_current_user
from src.users.models import User
from src.users.schemas import (
    AuthResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
    UserLoginRequest,
    UserProfileResponse,
    UserRegisterRequest,
    VerifyOTPRequest,
    VerifyOTPResponse,
)
from src.users.service import UserService
from src.utils.mail import send_otp_email, send_welcome_email

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])
users_router = APIRouter(prefix="/users", tags=["Users"])


@auth_router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Registers a user with lowercase username and email, hashes the password, sends a welcome email via FastMail, and returns a JWT access token.",
)
async def register(
    body: UserRegisterRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    user, access_token = await UserService.register_user(db, body)
    
    # Send welcome email from the Splitzy team in background
    background_tasks.add_task(
        send_welcome_email,
        email=user.email,
        full_name=user.full_name,
        username=user.username,
    )
    
    return AuthResponse(access_token=access_token, user=UserProfileResponse.model_validate(user))


@auth_router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Login user",
    description="Authenticates via username or email and password, returning a JWT access token.",
)
async def login(
    body: UserLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    user, access_token = await UserService.authenticate_user(db, body)
    return AuthResponse(access_token=access_token, user=UserProfileResponse.model_validate(user))


@auth_router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="Request password reset OTP",
    description="Validates that email belongs to a registered user, returns user details (username, full_name, email), and sends a 6-digit OTP to the email.",
)
@auth_router.post(
    "/request-otp",
    response_model=ForgotPasswordResponse,
    include_in_schema=False,
)
async def forgot_password(
    body: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    user, otp = await UserService.request_password_reset(db, body.email)

    # Dispatch OTP email in background via FastMail
    background_tasks.add_task(
        send_otp_email,
        email=user.email,
        otp=otp,
        full_name=user.full_name,
    )

    return ForgotPasswordResponse(
        username=user.username,
        full_name=user.full_name,
        fullname=user.full_name,
        email=user.email,
        message="A 6-digit OTP has been sent to your registered email address",
    )


@auth_router.post(
    "/verify-otp",
    response_model=VerifyOTPResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify 6-digit OTP",
    description="Validates the 6-digit OTP sent to the user's email. Returns true in response when verified.",
)
async def verify_otp(
    body: VerifyOTPRequest,
):
    UserService.verify_password_reset_otp(body.email, body.otp)
    return VerifyOTPResponse(
        success=True,
        verified=True,
        message="OTP verified successfully",
    )


@auth_router.post(
    "/reset-password",
    response_model=ResetPasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset password with new password",
    description="Updates the user's password in the database after OTP verification.",
)
@auth_router.post(
    "/update-password",
    response_model=ResetPasswordResponse,
    include_in_schema=False,
)
async def reset_password(
    body: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    await UserService.reset_password(db, body.email, body.new_password)
    return ResetPasswordResponse(
        success=True,
        message="Password has been updated successfully",
    )


@users_router.get(
    "/me",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
    description="Returns the profile of the currently authenticated user.",
)
async def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
):
    return current_user


@users_router.get(
    "/search",
    response_model=list[UserProfileResponse],
    status_code=status.HTTP_200_OK,
    summary="Search users",
    description="Search registered users by username, full_name, or email with case-insensitive trigram matching, excluding self.",
)
async def search_users(
    q: Annotated[str, Query(min_length=1, max_length=100, description="Search query string")],
    current_user: Annotated[User, Depends(get_current_user)],
    limit: Annotated[int, Query(ge=1, le=100, description="Maximum number of users to return")] = 20,
    db: AsyncSession = Depends(get_db),
):
    users = await UserService.search_users(
        db=db,
        query=q,
        current_user_id=current_user.id,
        limit=limit,
    )
    return users
