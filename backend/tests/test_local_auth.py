from pathlib import Path
import tempfile
import unittest

from app.services.local_auth import (
    AccountAlreadyExistsError,
    InvalidCredentialsError,
    LocalAuthStore,
)


class LocalAuthTests(unittest.TestCase):
    def test_account_and_session_survive_auth_store_reopen(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "healthlens.sqlite3"
            first = LocalAuthStore(path)
            account, token = first.create_account(
                "  Saksham   Example ",
                "Saksham@example.com",
                "safe-local-password",
            )
            self.assertEqual(account.full_name, "Saksham Example")
            self.assertEqual(first.get_account(token), account)

            reopened = LocalAuthStore(path)
            self.assertEqual(reopened.get_account(token), account)
            with self.assertRaises(AccountAlreadyExistsError):
                reopened.create_account(
                    "Different Name",
                    "saksham@example.com",
                    "another-password",
                )
            with self.assertRaises(InvalidCredentialsError):
                reopened.sign_in("saksham@example.com", "wrong-password")

            reopened.end_session(token)
            self.assertIsNone(reopened.get_account(token))


if __name__ == "__main__":
    unittest.main()
