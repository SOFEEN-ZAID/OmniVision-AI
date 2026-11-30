
import secrets
import time
import threading
import hashlib


class AuthManager:

    def __init__(self, username, password):
        self.username = username
        self.password = password

        self.sessions = {}
        self.lock = threading.RLock()

        self.session_duration = 3600
        self.max_sessions = 5

        self.failed_attempts = []
        self.max_failed_attempts = 5
        self.lockout_duration = 300

    def verify_credentials(self, username, password):
        valid_user = secrets.compare_digest(
            username.encode("utf-8"),
            self.username.encode("utf-8")
        )

        valid_password = secrets.compare_digest(
            password.encode("utf-8"),
            self.password.encode("utf-8")
        )

        return valid_user and valid_password

    def token_hash(self, token):
        return hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

    def cleanup_sessions(self):
        with self.lock:
            now = time.monotonic()

            expired = [
                key for key, session in self.sessions.items()
                if session["expires_at"] <= now
            ]

            for key in expired:
                self.sessions.pop(key, None)

    def create_session(self):
        with self.lock:
            self.cleanup_sessions()

            if len(self.sessions) >= self.max_sessions:
                return None

            token = secrets.token_urlsafe(32)
            key = self.token_hash(token)

            self.sessions[key] = {
                "created_at": time.monotonic(),
                "expires_at": (
                    time.monotonic() + self.session_duration
                )
            }

            return token

    def validate_session(self, token):
        if not token or len(token) > 128:
            return False

        with self.lock:
            self.cleanup_sessions()
            key = self.token_hash(token)

            return key in self.sessions

    def logout(self, token):
        if not token:
            return

        with self.lock:
            key = self.token_hash(token)
            self.sessions.pop(key, None)

    def revoke_all_sessions(self):
        with self.lock:
            self.sessions.clear()

    def login_allowed(self):
        with self.lock:
            now = time.monotonic()

            self.failed_attempts = [
                attempt
                for attempt in self.failed_attempts
                if now - attempt < self.lockout_duration
            ]

            return (
                len(self.failed_attempts)
                < self.max_failed_attempts
            )

    def record_failed_login(self):
        with self.lock:
            if self.login_allowed():
                self.failed_attempts.append(
                    time.monotonic()
                )

    def clear_failed_logins(self):
        with self.lock:
            self.failed_attempts.clear()
