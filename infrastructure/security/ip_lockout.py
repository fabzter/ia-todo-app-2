"""
In-memory IP lockout mechanism for failed login attempts.
Implements AUTH-002 requirement for rate limiting.
"""
import os
import threading
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional


class IPLockoutManager:
    """Manages IP-based lockout for failed login attempts."""

    def __init__(self, max_attempts: int = 10, lockout_duration_minutes: int = 10):
        """
        Initialize the IP lockout manager.

        Args:
            max_attempts: Maximum failed attempts before lockout
            lockout_duration_minutes: Duration of lockout in minutes
        """
        self.max_attempts = max_attempts
        self.lockout_duration = timedelta(minutes=lockout_duration_minutes)
        self._attempts: Dict[str, list] = {}
        self._lockouts: Dict[str, datetime] = {}
        self._lock = threading.Lock()

    def is_locked_out(self, ip_address: str) -> bool:
        """
        Check if an IP address is currently locked out.

        Args:
            ip_address: The IP address to check

        Returns:
            True if the IP is locked out, False otherwise
        """
        # Skip lockout check if disabled for testing
        if os.getenv("DISABLE_IP_LOCKOUT", "false").lower() == "true":
            return False

        with self._lock:
            self._cleanup_expired_lockouts()
            return ip_address in self._lockouts

    def _cleanup_expired_lockouts(self) -> None:
        """Remove expired lockouts."""
        now = datetime.now(timezone.utc)
        expired_ips = [
            ip for ip, lockout_time in self._lockouts.items() if lockout_time <= now
        ]
        for ip in expired_ips:
            del self._lockouts[ip]
            if ip in self._attempts:
                del self._attempts[ip]

    def record_failed_attempt(self, ip_address: str) -> None:
        """
        Record a failed login attempt for an IP address.

        Args:
            ip_address: The IP address that failed to log in
        """
        with self._lock:
            now = datetime.now(timezone.utc)

            # Initialize attempts list if not exists
            if ip_address not in self._attempts:
                self._attempts[ip_address] = []

            # Add current attempt
            self._attempts[ip_address].append(now)

            # Remove attempts older than lockout duration
            cutoff_time = now - self.lockout_duration
            self._attempts[ip_address] = [
                attempt
                for attempt in self._attempts[ip_address]
                if attempt > cutoff_time
            ]

            # Check if we should lock out this IP
            if len(self._attempts[ip_address]) >= self.max_attempts:
                self._lockouts[ip_address] = now + self.lockout_duration

    def record_successful_attempt(self, ip_address: str) -> None:
        """
        Record a successful login attempt, clearing any failed attempts.

        Args:
            ip_address: The IP address that successfully logged in
        """
        with self._lock:
            if ip_address in self._attempts:
                del self._attempts[ip_address]
            if ip_address in self._lockouts:
                del self._lockouts[ip_address]

    def get_remaining_lockout_time(self, ip_address: str) -> Optional[timedelta]:
        """
        Get the remaining lockout time for an IP address.

        Args:
            ip_address: The IP address to check

        Returns:
            Remaining lockout time, or None if not locked out
        """
        with self._lock:
            if ip_address not in self._lockouts:
                return None

            lockout_time = self._lockouts[ip_address]
            remaining = lockout_time - datetime.now(timezone.utc)

            if remaining.total_seconds() <= 0:
                # Lockout has expired
                del self._lockouts[ip_address]
                if ip_address in self._attempts:
                    del self._attempts[ip_address]
                return None

            return remaining

    def get_failed_attempts_count(self, ip_address: str) -> int:
        """
        Get the number of recent failed attempts for an IP address.

        Args:
            ip_address: The IP address to check

        Returns:
            Number of recent failed attempts
        """
        with self._lock:
            if ip_address not in self._attempts:
                return 0

            # Clean up old attempts
            now = datetime.now(timezone.utc)
            cutoff_time = now - self.lockout_duration
            self._attempts[ip_address] = [
                attempt
                for attempt in self._attempts[ip_address]
                if attempt > cutoff_time
            ]

            return len(self._attempts[ip_address])


# Global instance for the application
ip_lockout_manager = IPLockoutManager()
