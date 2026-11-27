from dataclasses import dataclass
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import sqlite3
from typing import Iterator
from uuid import uuid4


PASSWORD_ITERATIONS = 310_000
SESSION_TTL_SECONDS = 30 * 24 * 60 * 60
DEFAULT_DATABASE_PATH = Path(__file__).resolve().parents[2] / "data" / "healthlens.sqlite3"


class AccountAlreadyExistsError(ValueError):
    pass


class InvalidCredentialsError(ValueError):
    pass


@dataclass(frozen=True)
class LocalAccount:
    id: str
    email: str
    full_name: str


class LocalAuthStore:
    def __init__(self, database_path: str | Path | None = None) -> None:
        configured_path = database_path or os.environ.get("HEALTHLENS_DB_PATH")
        self.path = Path(configured_path or DEFAULT_DATABASE_PATH).expanduser().resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS local_users (
                    id TEXT PRIMARY KEY,
                    email TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    password_salt BLOB NOT NULL,
                    password_hash BLOB NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS local_sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES local_users(id) ON DELETE CASCADE,
                    expires_at REAL NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS local_sessions_user_id_idx
                    ON local_sessions(user_id);
                """
            )
            connection.execute("PRAGMA foreign_keys = ON")

    def create_account(
        self,
        full_name: str,
        email: str,
        password: str,
    ) -> tuple[LocalAccount, str]:
        clean_name = " ".join(full_name.split())
        normalized_email = email.strip().casefold()
        if not clean_name:
            raise ValueError("Enter your name.")
        if len(clean_name) > 100:
            raise ValueError("Name must be 100 characters or fewer.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized_email):
            raise ValueError("Enter a valid email address.")
        if len(password) < 8 or len(password) > 128:
            raise ValueError("Password must be between 8 and 128 characters.")

        user_id = str(uuid4())
        salt = secrets.token_bytes(16)
        password_hash = self._password_hash(password, salt)
        now = datetime.now(timezone.utc).isoformat()
        try:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO local_users
                        (id, email, full_name, password_salt, password_hash, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, normalized_email, clean_name, salt, password_hash, now),
                )
        except sqlite3.IntegrityError as error:
            raise AccountAlreadyExistsError(
                "An account with this email already exists on this computer."
            ) from error

        account = LocalAccount(user_id, normalized_email, clean_name)
        return account, self._create_session(user_id)

    def sign_in(self, email: str, password: str) -> tuple[LocalAccount, str]:
        normalized_email = email.strip().casefold()
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, email, full_name, password_salt, password_hash
                FROM local_users
                WHERE email = ?
                """,
                (normalized_email,),
            ).fetchone()
        if row is None:
            raise InvalidCredentialsError("Email or password is incorrect.")

        candidate = self._password_hash(password, row["password_salt"])
        if not hmac.compare_digest(candidate, row["password_hash"]):
            raise InvalidCredentialsError("Email or password is incorrect.")
        account = LocalAccount(row["id"], row["email"], row["full_name"])
        return account, self._create_session(account.id)

    def get_account(self, session_token: str | None) -> LocalAccount | None:
        if not session_token:
            return None
        token_hash = hashlib.sha256(session_token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).timestamp()
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT users.id, users.email, users.full_name
                FROM local_sessions AS sessions
                JOIN local_users AS users ON users.id = sessions.user_id
                WHERE sessions.token_hash = ? AND sessions.expires_at > ?
                """,
                (token_hash, now),
            ).fetchone()
        if row is None:
            return None
        return LocalAccount(row["id"], row["email"], row["full_name"])

    def end_session(self, session_token: str | None) -> None:
        if not session_token:
            return
        token_hash = hashlib.sha256(session_token.encode("utf-8")).hexdigest()
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM local_sessions WHERE token_hash = ?",
                (token_hash,),
            )

    def _create_session(self, user_id: str) -> str:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc)
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO local_sessions (token_hash, user_id, expires_at, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    token_hash,
                    user_id,
                    (now + timedelta(seconds=SESSION_TTL_SECONDS)).timestamp(),
                    now.isoformat(),
                ),
            )
            connection.execute(
                "DELETE FROM local_sessions WHERE expires_at <= ?",
                (now.timestamp(),),
            )
        return token

    @staticmethod
    def _password_hash(password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_ITERATIONS,
        )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()
