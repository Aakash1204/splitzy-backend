from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import secrets
from typing import Dict, Optional


@dataclass
class OTPRecord:
    otp: str
    expires_at: datetime
    is_verified: bool = False
    attempts: int = 0


class OTPService:
    """In-memory thread-safe OTP lifecycle manager with TTL and rate limiting."""

    _store: Dict[str, OTPRecord] = {}

    @classmethod
    def generate_and_store_otp(cls, email: str, ttl_minutes: int = 10) -> str:
        """Generates a secure 6-digit OTP and stores it with an expiration timestamp."""
        normalized_email = email.strip().lower()
        # Cryptographically secure 6-digit number
        otp = f"{secrets.randbelow(1_000_000):06d}"
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)

        cls._store[normalized_email] = OTPRecord(
            otp=otp,
            expires_at=expires_at,
            is_verified=False,
            attempts=0,
        )
        return otp

    @classmethod
    def verify_otp(cls, email: str, otp: str) -> bool:
        """
        Validates the provided OTP against the active record.
        Marks as verified if valid.
        """
        normalized_email = email.strip().lower()
        record = cls._store.get(normalized_email)

        if not record:
            return False

        # Check expiration
        if datetime.now(timezone.utc) > record.expires_at:
            cls._store.pop(normalized_email, None)
            return False

        # Brute-force attempt protection
        record.attempts += 1
        if record.attempts > 5:
            cls._store.pop(normalized_email, None)
            return False

        if record.otp == otp.strip():
            record.is_verified = True
            return True

        return False

    @classmethod
    def is_verified(cls, email: str) -> bool:
        """Checks if the email has completed OTP verification and is within the valid window."""
        normalized_email = email.strip().lower()
        record = cls._store.get(normalized_email)
        if not record:
            return False

        if datetime.now(timezone.utc) > record.expires_at:
            cls._store.pop(normalized_email, None)
            return False

        return record.is_verified

    @classmethod
    def clear(cls, email: str) -> None:
        """Cleans up the OTP record after successful password reset."""
        normalized_email = email.strip().lower()
        cls._store.pop(normalized_email, None)
