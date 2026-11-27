import unittest
from uuid import uuid4
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import datetime, timezone

from app.schemas import ReportResponse
from app.services.report_store import ReportStore


class ReportStoreOwnershipTests(unittest.TestCase):
    def test_in_memory_reports_are_scoped_to_the_owner(self):
        store = ReportStore()
        owner = str(uuid4())
        other_user = str(uuid4())
        try:
            record, _ = store.register(
                owner,
                "synthetic-cbc.png",
                "image/png",
                100,
                ".png",
            )

            self.assertIs(store.get(record.report_id, owner), record)
            self.assertIsNone(store.get(record.report_id, other_user))
            self.assertEqual([item.report_id for item in store.all(owner)], [record.report_id])
            self.assertEqual(store.all(other_user), [])
        finally:
            store.close()

    def test_only_the_owner_can_delete_a_report(self):
        store = ReportStore()
        owner = str(uuid4())
        other_user = str(uuid4())
        try:
            record, _ = store.register(
                owner,
                "synthetic-cbc.png",
                "image/png",
                100,
                ".png",
            )

            self.assertFalse(store.delete_report(record.report_id, other_user))
            self.assertIsNotNone(store.get(record.report_id, owner))
            self.assertTrue(store.delete_report(record.report_id, owner))
            self.assertIsNone(store.get(record.report_id, owner))
        finally:
            store.close()

    def test_sqlite_report_results_survive_store_restart(self):
        with TemporaryDirectory() as temporary:
            database_path = Path(temporary) / "healthlens.sqlite3"
            owner = str(uuid4())
            store = ReportStore(sqlite_path=database_path)
            record, _ = store.register(
                owner,
                "synthetic-cbc.png",
                "image/png",
                100,
                ".png",
            )
            record.status = "Analysed"
            record.result = ReportResponse(
                id=record.report_id,
                title=record.filename,
                category="Complete Blood Count",
                date=datetime.now(timezone.utc),
                status="Analysed",
                parameters=[],
                observations=[],
                warnings=[],
                history={},
                pages_processed=1,
            )
            store.save_result(record)
            store.close()

            reopened = ReportStore(sqlite_path=database_path)
            try:
                saved = reopened.get(record.report_id, owner)
                self.assertIsNotNone(saved)
                self.assertEqual(saved.result.title, "synthetic-cbc.png")
            finally:
                reopened.close()


if __name__ == "__main__":
    unittest.main()
