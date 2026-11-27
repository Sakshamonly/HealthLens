import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
from typing import Iterator
from uuid import uuid4
from uuid import UUID

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

from app.schemas import ReportResponse


@dataclass
class StoredReport:
    report_id: str
    user_id: str
    filename: str
    file_type: str
    file_size: int
    uploaded_at: datetime
    work_dir: Path
    file_path: Path | None
    status: str = "Pending"
    result: ReportResponse | None = None
    consent_version: str = "privacy-v1"
    consented_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ReportStore:
    def __init__(
        self,
        database_url: str | None = None,
        sqlite_path: str | Path | None = None,
    ) -> None:
        base_dir = os.environ.get("HEALTHLENS_STORAGE_ROOT")
        if base_dir:
            Path(base_dir).mkdir(parents=True, exist_ok=True)
        self.root = Path(
            tempfile.mkdtemp(prefix="healthlens-", dir=base_dir)
        )
        self.records: dict[str, StoredReport] = {}
        self.locks: dict[str, asyncio.Lock] = {}
        self.pool = (
            ConnectionPool(
                conninfo=database_url,
                min_size=1,
                max_size=5,
                kwargs={"row_factory": dict_row},
            )
            if database_url
            else None
        )
        self.sqlite_path = (
            Path(sqlite_path).expanduser().resolve()
            if sqlite_path is not None and self.pool is None
            else None
        )
        if self.pool:
            self.pool.wait()
            with self.pool.connection() as connection:
                connection.execute(
                    """
                    UPDATE public.reports
                    SET status = 'Failed'
                    WHERE status IN ('Pending', 'Processing')
                    """
                )
        elif self.sqlite_path:
            self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
            with self._sqlite_connection() as connection:
                connection.execute("PRAGMA journal_mode = WAL")
                connection.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS reports (
                        id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        filename TEXT NOT NULL,
                        file_type TEXT NOT NULL,
                        file_size INTEGER NOT NULL CHECK (file_size > 0),
                        uploaded_at TEXT NOT NULL,
                        status TEXT NOT NULL CHECK (
                            status IN ('Pending', 'Processing', 'Analysed', 'Failed')
                        ),
                        analysis TEXT,
                        consent_version TEXT NOT NULL,
                        consented_at TEXT NOT NULL,
                        CHECK ((status = 'Analysed') = (analysis IS NOT NULL))
                    );
                    CREATE INDEX IF NOT EXISTS reports_user_uploaded_at_idx
                        ON reports(user_id, uploaded_at DESC);
                    UPDATE reports
                    SET status = 'Failed'
                    WHERE status IN ('Pending', 'Processing');
                    """
                )

    def register(
        self,
        user_id: str,
        filename: str,
        file_type: str,
        file_size: int,
        suffix: str,
        consent_version: str = "privacy-v1",
    ) -> tuple[StoredReport, Path]:
        report_id = uuid4().hex
        work_dir = self.root / report_id
        work_dir.mkdir()
        file_path = work_dir / f"upload{suffix}"
        uploaded_at = datetime.now(timezone.utc)
        record = StoredReport(
            report_id=report_id,
            user_id=user_id,
            filename=filename,
            file_type=file_type,
            file_size=file_size,
            uploaded_at=uploaded_at,
            work_dir=work_dir,
            file_path=file_path,
            consent_version=consent_version,
            consented_at=uploaded_at,
        )
        self.records[report_id] = record
        self.locks[report_id] = asyncio.Lock()
        return record, file_path

    def get(self, report_id: str, user_id: str) -> StoredReport | None:
        record = self.records.get(report_id)
        if record:
            return record if record.user_id == user_id else None
        if not self.pool and not self.sqlite_path:
            return None
        if self.pool:
            with self.pool.connection() as connection:
                row = connection.execute(
                    """
                    SELECT id, user_id, filename, file_type, file_size, uploaded_at,
                           status, analysis, consent_version, consented_at
                    FROM public.reports
                    WHERE id = %s AND user_id = %s
                    """,
                    (UUID(report_id), UUID(user_id)),
                ).fetchone()
        else:
            with self._sqlite_connection() as connection:
                row = connection.execute(
                    "SELECT * FROM reports WHERE id = ? AND user_id = ?",
                    (report_id, user_id),
                ).fetchone()
        return self._from_row(row) if row else None

    def all(self, user_id: str) -> list[StoredReport]:
        records = {
            record.report_id: record
            for record in self.records.values()
            if record.user_id == user_id
        }
        if self.pool:
            with self.pool.connection() as connection:
                rows = connection.execute(
                    """
                    SELECT id, user_id, filename, file_type, file_size, uploaded_at,
                           status, analysis, consent_version, consented_at
                    FROM public.reports
                    WHERE user_id = %s
                    ORDER BY uploaded_at DESC
                    """,
                    (UUID(user_id),),
                ).fetchall()
            for row in rows:
                report_id = str(row["id"]).replace("-", "")
                if report_id not in records:
                    record = self._from_row(row)
                    if record is not None:
                        records[record.report_id] = record
        elif self.sqlite_path:
            with self._sqlite_connection() as connection:
                rows = connection.execute(
                    "SELECT * FROM reports WHERE user_id = ? ORDER BY uploaded_at DESC",
                    (user_id,),
                ).fetchall()
            for row in rows:
                report_id = str(row["id"]).replace("-", "")
                if report_id not in records:
                    record = self._from_row(row)
                    if record is not None:
                        records[record.report_id] = record
        return sorted(
            records.values(),
            key=lambda record: record.uploaded_at,
            reverse=True,
        )

    def save_result(self, record: StoredReport) -> None:
        if not self.pool and not self.sqlite_path:
            return
        payload = (
            record.result.model_dump(mode="json")
            if record.result is not None
            else None
        )
        if self.pool:
            with self.pool.connection() as connection:
                connection.execute(
                    """
                    INSERT INTO public.reports
                        (id, user_id, filename, file_type, file_size, uploaded_at,
                         status, analysis, consent_version, consented_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE
                    SET status = EXCLUDED.status,
                        analysis = EXCLUDED.analysis,
                        file_type = EXCLUDED.file_type,
                        file_size = EXCLUDED.file_size
                    WHERE public.reports.user_id = EXCLUDED.user_id
                    """,
                    (
                        UUID(record.report_id),
                        UUID(record.user_id),
                        record.filename,
                        record.file_type,
                        record.file_size,
                        record.uploaded_at,
                        record.status,
                        Jsonb(payload) if payload is not None else None,
                        record.consent_version,
                        record.consented_at,
                    ),
                )
        else:
            with self._sqlite_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO reports
                        (id, user_id, filename, file_type, file_size, uploaded_at,
                         status, analysis, consent_version, consented_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        status = excluded.status,
                        analysis = excluded.analysis,
                        file_type = excluded.file_type,
                        file_size = excluded.file_size
                    WHERE reports.user_id = excluded.user_id
                    """,
                    (
                        record.report_id,
                        record.user_id,
                        record.filename,
                        record.file_type,
                        record.file_size,
                        record.uploaded_at.isoformat(),
                        record.status,
                        json.dumps(payload) if payload is not None else None,
                        record.consent_version,
                        record.consented_at.isoformat(),
                    ),
                )

    def _from_row(self, row: dict | None) -> StoredReport | None:
        if row is None:
            return None
        report_id = str(row["id"]).replace("-", "")
        analysis = row["analysis"]
        if isinstance(analysis, str):
            analysis = json.loads(analysis)
        result = ReportResponse.model_validate(analysis) if analysis else None
        uploaded_at = row["uploaded_at"]
        if isinstance(uploaded_at, str):
            uploaded_at = datetime.fromisoformat(uploaded_at)
        consented_at = row["consented_at"]
        if isinstance(consented_at, str):
            consented_at = datetime.fromisoformat(consented_at)
        record = StoredReport(
            report_id=report_id,
            user_id=str(row["user_id"]),
            filename=row["filename"],
            file_type=row["file_type"],
            file_size=row["file_size"],
            uploaded_at=uploaded_at,
            work_dir=self.root / report_id,
            file_path=None,
            status=row["status"],
            result=result,
            consent_version=row["consent_version"],
            consented_at=consented_at,
        )
        self.records[report_id] = record
        self.locks.setdefault(report_id, asyncio.Lock())
        return record

    def release_source(self, record: StoredReport) -> None:
        shutil.rmtree(record.work_dir, ignore_errors=True)
        record.file_path = None

    def clear_processing(self, record: StoredReport) -> None:
        shutil.rmtree(record.work_dir / "processing", ignore_errors=True)

    def close_report(self, record: StoredReport) -> None:
        self.records.pop(record.report_id, None)
        self.locks.pop(record.report_id, None)
        if self.pool:
            with self.pool.connection() as connection:
                connection.execute(
                    "DELETE FROM public.reports WHERE id = %s AND user_id = %s",
                    (UUID(record.report_id), UUID(record.user_id)),
                )
        elif self.sqlite_path:
            with self._sqlite_connection() as connection:
                connection.execute(
                    "DELETE FROM reports WHERE id = ? AND user_id = ?",
                    (record.report_id, record.user_id),
                )
        shutil.rmtree(record.work_dir, ignore_errors=True)

    def delete_report(self, report_id: str, user_id: str) -> bool:
        record = self.get(report_id, user_id)
        if record is None:
            return False
        self.close_report(record)
        return True

    def close(self) -> None:
        if self.pool:
            self.pool.close()
        shutil.rmtree(self.root, ignore_errors=True)
        self.records.clear()
        self.locks.clear()

    @contextmanager
    def _sqlite_connection(self) -> Iterator[sqlite3.Connection]:
        if self.sqlite_path is None:
            raise RuntimeError("SQLite report storage is not configured.")
        connection = sqlite3.connect(self.sqlite_path, timeout=30)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            with connection:
                yield connection
        finally:
            connection.close()
