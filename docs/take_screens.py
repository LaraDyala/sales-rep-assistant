# docs/take_screens.py – screenshots for README and LinkedIn with headless Microsoft Edge.
# The app must be running:  python -m streamlit run streamlit_app.py --server.port 8521
# Run:  python docs/take_screens.py            (all)   |   python docs/take_screens.py overview
import subprocess
import sys
import tempfile
from pathlib import Path

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE = "http://localhost:8521"
OUT = Path(__file__).parent / "screens"
PAGES = {"overview": "", "customers": "customers", "orders": "orders", "new-order": "new-order"}
TABLET = {"tablet-portrait": (820, 1180), "tablet-landscape": (1180, 820)}   # iPad 10.9″
SHOTS = [  # (page, language, colour scheme)
    ("overview", "en", "light"), ("customers", "en", "light"), ("orders", "en", "light"),
    ("new-order", "en", "light"), ("overview", "en", "dark"), ("new-order", "en", "dark"),
    ("overview", "pl", "light"), ("new-order", "pl", "light"),
    ("overview", "uk", "light"), ("new-order", "uk", "light"),
]


def shot(page, lang, scheme, width=1440, height=1100, suffix=""):
    OUT.mkdir(exist_ok=True)
    target = OUT / f"{page}_{lang}_{scheme}{suffix}.png"
    for _attempt in range(3):          # Streamlit sometimes is still drawing – a near-empty image is retried
        _capture(page, lang, scheme, width, height, target)
        if target.exists() and target.stat().st_size > 40_000:
            break
    print(target.name, target.stat().st_size if target.exists() else "FAILED")


def _capture(page, lang, scheme, width, height, target):
    subprocess.run([
        EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        f"--window-size={width},{height}", "--force-device-scale-factor=1",
        "--virtual-time-budget=25000",
        f"--blink-settings=preferredColorScheme={1 if scheme == 'light' else 0}",
        f"--user-data-dir={tempfile.mkdtemp()}",
        f"--screenshot={target}",
        f"{BASE}/{PAGES[page]}?lang={lang}",
    ], capture_output=True, check=False)


if __name__ == "__main__":
    wanted = sys.argv[1:]
    for page, lang, scheme in SHOTS:
        if not wanted or page in wanted:
            shot(page, lang, scheme)
    for page in ["overview", "new-order"]:                 # the main device: a tablet
        if not wanted or page in wanted:
            for name, (w, h) in TABLET.items():
                shot(page, "en", "light", w, h, f"_{name}")
