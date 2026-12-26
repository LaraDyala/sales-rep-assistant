# streamlit_app.py – ENTRY POINT of the interface.
# One command is enough:      python -m streamlit run streamlit_app.py
# With a separate API server: python -m fastapi dev api.py   (the app finds it on its own)
#
# The interface never reads the database: all data goes through the API (see ui/client.py).
# Designed tablet-first: sales reps read it on a tablet, mostly on the road (see DESIGN.md).
from pathlib import Path

import streamlit as st

from ui import theme
from ui.client import API_URL, ApiDown, get_client
from ui.i18n import DEFAULT_LANGUAGE, LANGUAGES, t
from ui.views import customers, new_order, orders, overview

ASSETS = Path(__file__).parent / "assets"

st.set_page_config(page_title="Rep Assistant", page_icon=str(ASSETS / "icon.svg"), layout="wide",
                   initial_sidebar_state="collapsed")

# Language first: page titles in the navigation depend on it.
# A link can open the app in a chosen language: ?lang=pl or ?lang=uk (for a Polish or Ukrainian post).
# Clicking the active language again empties the switcher – then the last choice stays.
if "lang_last" not in st.session_state and st.query_params.get("lang") in LANGUAGES:
    st.session_state["lang"] = st.query_params["lang"]
if st.session_state.get("lang") not in LANGUAGES:
    st.session_state["lang"] = st.session_state.get("lang_last", DEFAULT_LANGUAGE)
st.session_state["lang_last"] = st.session_state["lang"]

theme.inject_css()
st.logo(str(ASSETS / "logo.svg"), size="large", icon_image=str(ASSETS / "logo.svg"))

pages = [
    st.Page(overview, title=t("nav.overview"), icon=":material/space_dashboard:", url_path="overview", default=True),
    st.Page(customers, title=t("nav.customers"), icon=":material/group:", url_path="customers"),
    st.Page(orders, title=t("nav.orders"), icon=":material/receipt_long:", url_path="orders"),
    st.Page(new_order, title=t("nav.new_order"), icon=":material/price_check:", url_path="new-order"),
]
# top bar instead of a sidebar: the whole tablet width stays for content, the menu is always in reach
page = st.navigation(pages, position="top")

# connect (first start in demo mode builds the database and trains the model)
try:
    with st.spinner(t("sidebar.preparing")):
        client = get_client()
except ApiDown:
    client = None

try:
    if client is None:
        raise ApiDown()
    client.request("GET", "/api/health")
    page.run()
except ApiDown:
    st.error(t("error.api_down", url=API_URL))
    st.info(t("error.api_down_hint"))

status = t("sidebar.mode_embedded") if client and client.mode == "embedded" else t("sidebar.mode_http")
st.markdown(f'<div class="sra-footer"><span class="sra-status"><span class="sra-dot"></span>{status}</span>'
            f'<span>{t("sidebar.data")}</span></div>', unsafe_allow_html=True)
