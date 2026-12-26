# tests/test_ui.py – interface checks: translations are complete and every page renders
# in every language without errors (Streamlit AppTest, API in embedded mode).
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ui.i18n import LANGUAGES, STRINGS

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["overview", "customers", "orders", "new_order"]


def test_every_text_has_every_language():
    missing = [key for key, texts in STRINGS.items() if set(texts) != set(LANGUAGES)]
    assert missing == []


def test_placeholders_match_across_languages():
    for key, texts in STRINGS.items():
        names = {lang: set(re.findall(r"{(\w+)}", text)) for lang, text in texts.items()}
        assert len({frozenset(v) for v in names.values()}) == 1, key


def test_every_key_used_in_code_exists():
    code = "".join(p.read_text(encoding="utf-8") for p in [ROOT / "streamlit_app.py", *ROOT.glob("ui/*.py")] if p.name != "i18n.py")
    used = set(re.findall(r'\bt\(\s*"([\w.\-+ ]+)"', code))
    assert used - set(STRINGS) == set()


@pytest.mark.parametrize("lang", list(LANGUAGES))
def test_app_shell_renders(monkeypatch, lang):
    monkeypatch.setenv("API_MODE", "embedded")
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60)
    at.session_state["lang"] = lang
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]


def _render(page):
    """Runs one page on its own – AppTest cannot switch to pages defined as functions."""
    from ui import theme, views
    theme.inject_css()
    getattr(views, page)()


@pytest.mark.parametrize("lang", list(LANGUAGES))
@pytest.mark.parametrize("page", PAGES)
def test_page_renders(monkeypatch, lang, page):
    monkeypatch.setenv("API_MODE", "embedded")
    at = AppTest.from_function(_render, args=(page,), default_timeout=60)
    at.session_state["lang"] = lang
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]


def test_apply_safe_discount_and_save(monkeypatch, tmp_path):
    """The main flow on the New order page: warning -> apply the safe discount -> save."""
    import shutil

    import api
    test_db = tmp_path / "test.db"
    shutil.copy(api.DB_FILE, test_db)
    monkeypatch.setattr(api, "DB_FILE", test_db)          # saving must not touch the real database
    monkeypatch.setenv("API_MODE", "embedded")

    at = AppTest.from_function(_render, args=("new_order",), default_timeout=60)
    at.run()
    assert at.slider(key="new_discount").value == 30
    apply = [b for b in at.button if b.label.startswith("Apply")]
    assert apply, "a warning with a safer discount should offer the Apply button"
    apply[0].click().run()
    assert at.slider(key="new_discount").value == 10
    assert not [b for b in at.button if b.label.startswith("Apply")]     # no warning any more

    [b for b in at.button if b.label == "Save order"][0].click().run()
    assert not at.exception
    assert any("saved" in s.value for s in at.success)
