# tests/conftest.py – pytest runs this file first.
# Test logs go to a temp file so they do not mix with the real app.log.
import tempfile
from pathlib import Path

import prepare

prepare.LOG_FILE = Path(tempfile.gettempdir()) / "sales_rep_assistant_tests.log"
