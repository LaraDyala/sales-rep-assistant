# ui/views.py – THE FOUR PAGES: Overview, Customers, Orders, New order.
# Pages only display data: every number comes from the API through ui/client.py.
import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from prepare import DISCOUNT_BANDS
from ui import theme
from ui.client import call, get_json, log, refresh
from ui.i18n import LANGUAGES, label, month_name, t

REGIONS = ["Central", "East", "South", "West"]
SUB_CATEGORIES = {
    "Furniture": ["Bookcases", "Chairs", "Furnishings", "Tables"],
    "Office Supplies": ["Appliances", "Art", "Binders", "Envelopes", "Fasteners",
                        "Labels", "Paper", "Storage", "Supplies"],
    "Technology": ["Accessories", "Copiers", "Machines", "Phones"],
}


# ---------- small building blocks ----------
def page_header(title, lead, eyebrow=None):
    """Eyebrow + language switcher in one row, then the title and one line on what the page is for."""
    left, right = st.columns([1, 0.42], vertical_alignment="center")
    left.markdown(f'<div class="sra-eyebrow">{eyebrow or "&nbsp;"}</div>', unsafe_allow_html=True)
    with right, st.container(key="lang_switch"):
        st.segmented_control(t("sidebar.language"), list(LANGUAGES), format_func=LANGUAGES.get,
                             key="lang", selection_mode="single", label_visibility="collapsed")
    st.markdown(f'<h1 class="sra-title">{title}</h1><p class="sra-lead">{lead}</p>', unsafe_allow_html=True)


def section(title, sub=None):
    sub_html = f'<p class="sra-sub">{sub}</p>' if sub else '<div style="height:.75rem"></div>'
    st.markdown(f'<p class="sra-h">{title}</p>{sub_html}', unsafe_allow_html=True)


def insight(text):
    st.markdown(f'<div class="sra-insight"><b>{t("chart.insight")}</b><span>{text}</span></div>',
                unsafe_allow_html=True)


def empty_state(text):
    st.markdown(f'<div class="sra-empty">{text}</div>', unsafe_allow_html=True)


def fetch(path, **params):
    """GET from the API; an error answer is shown in the page and the page stops."""
    try:
        return get_json(path, **params)
    except RuntimeError as exc:
        code, detail = str(exc).split("|", 1)
        st.error(t("error.api_status", code=code, detail=detail))
        st.stop()


def show_validation_errors(resp):
    """422 from the API -> one readable line per wrong field."""
    for err in resp.json()["detail"]:
        field = err["loc"][-1]
        log.warning("Invalid input: %s – %s", field, err["msg"])
        st.error(t("error.field", field=label("field", field), msg=err["msg"]))


def plot(fig):
    st.plotly_chart(fig, config=theme.CHART_CONFIG, theme=None)


# ---------- 1. OVERVIEW ----------
def overview():
    page_header(t("overview.title"), t("overview.lead"), t("overview.eyebrow"))

    summary = fetch("/api/stats/summary")
    with st.container(key="row_kpis"):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(t("kpi.sales"), theme.money(summary["sales"], compact=True), border=True)
        c2.metric(t("kpi.profit"), theme.money(summary["profit"], compact=True), border=True)
        c3.metric(t("kpi.margin"), theme.pct(summary["margin_pct"]), border=True)
        c4.metric(t("kpi.loss_share"), theme.pct(summary["loss_share_pct"]), border=True,
                  help=t("kpi.loss_share_help"))
    st.caption(t("kpi.lines", lines=theme.count(summary["order_lines"]),
                 customers=theme.count(summary["customers"])))

    with st.container(key="row_stack_charts"):
        left, right = st.columns(2, gap="medium")
    with left, st.container(border=True, key="card_discounts"):
        discounts_card()
    with right, st.container(border=True, key="card_losses"):
        losses_card()
    with st.container(border=True, key="card_months"):
        months_card()


def discounts_card():
    tk = theme.tokens()
    section(t("chart.discounts.title"), t("chart.discounts.sub"))
    df = pd.DataFrame(fetch("/api/stats/discounts"))
    df["order"] = df["discount_band"].map(DISCOUNT_BANDS.index)       # ordinal: none -> 40+
    df = df.sort_values("order")
    df["label"] = [label("band", b) for b in df["discount_band"]]
    df["text"] = [theme.pct(v, signed=True) for v in df["margin_pct"]]

    fig = go.Figure(go.Bar(
        x=df["margin_pct"], y=df["label"], orientation="h",
        marker=dict(color=[tk["profit"] if v >= 0 else tk["loss"] for v in df["margin_pct"]],
                    cornerradius=4),
        text=df["text"], textposition="outside", cliponaxis=False,
        textfont=dict(color=tk["text"], size=13),
        hovertemplate="%{y}: %{text}<extra></extra>",
    ))
    lo, hi = df["margin_pct"].min(), df["margin_pct"].max()
    fig.update_layout(**theme.chart_layout(height=theme.bar_height(len(df)), bargap=theme.BAR_GAP))
    fig.update_xaxes(**theme.axis(range=[lo * 1.35, hi * 1.6], ticksuffix="%", zeroline=True,
                                  showgrid=False, showticklabels=False))
    fig.update_yaxes(**theme.axis(autorange="reversed", showgrid=False))
    plot(fig)
    insight(t("chart.discounts.insight", worst=theme.pct(lo)))
    with st.expander(t("chart.show_table")):
        st.dataframe(df[["label", "rows_count", "sales", "profit", "margin_pct"]], hide_index=True,
                     column_config={"label": t("col.discount"), "rows_count": t("col.orders"),
                                    "sales": st.column_config.NumberColumn(t("col.sales") + ", $", format="localized"),
                                    "profit": st.column_config.NumberColumn(t("col.profit") + ", $", format="localized"),
                                    "margin_pct": st.column_config.NumberColumn(t("col.margin") + ", %")})


def losses_card():
    tk = theme.tokens()
    section(t("chart.losses.title"), t("chart.losses.sub"))
    df = pd.DataFrame(fetch("/api/stats/loss-subcategories"))
    df["label"] = [label("sub", s) for s in df["sub_category"]]
    df["loss"] = -df["profit"]                       # length = size of the loss, so bars grow to the right
    df["text"] = [theme.money(v, compact=True) for v in df["profit"]]

    fig = go.Figure(go.Bar(
        x=df["loss"], y=df["label"], orientation="h",
        marker=dict(color=tk["loss"], cornerradius=4),
        text=df["text"], textposition="outside", cliponaxis=False,
        textfont=dict(color=tk["text"], size=13),
        hovertemplate="%{y}: %{text}<extra></extra>",
    ))
    fig.update_layout(**theme.chart_layout(height=theme.bar_height(len(df)), bargap=theme.BAR_GAP))
    fig.update_xaxes(**theme.axis(range=[0, df["loss"].max() * 1.3], showgrid=False,
                                  showticklabels=False, zeroline=True))
    fig.update_yaxes(**theme.axis(showgrid=False, autorange="reversed"))
    plot(fig)
    insight(t("chart.losses.insight", n=len(df), top=df["label"].iloc[0]))
    with st.expander(t("chart.show_table")):
        st.dataframe(df[["label", "sales", "profit"]], hide_index=True,
                     column_config={"label": t("col.sub_category"),
                                    "sales": st.column_config.NumberColumn(t("col.sales") + ", $", format="localized"),
                                    "profit": st.column_config.NumberColumn(t("col.profit") + ", $", format="localized")})


def months_card():
    tk = theme.tokens()
    section(t("chart.months.title"), t("chart.months.sub"))
    df = pd.DataFrame(fetch("/api/stats/months"))
    df["label"] = [month_name(m) for m in df["month"]]
    df["text"] = [theme.money(v, compact=True) for v in df["sales"]]
    peak = df["sales"].idxmax()

    fig = go.Figure(go.Bar(
        x=df["label"], y=df["sales"],
        marker=dict(color=tk["series_1"], cornerradius=4),
        customdata=df["text"], hovertemplate="%{x}: %{customdata}<extra></extra>",
    ))
    # one direct label – on the peak – the axis and tooltip carry the rest
    fig.add_annotation(x=df["label"][peak], y=df["sales"][peak], text=df["text"][peak], showarrow=False,
                       yshift=14, font=dict(color=tk["text"], size=13))
    fig.update_layout(**theme.chart_layout(height=260, bargap=0.55))
    fig.update_xaxes(**theme.axis(showgrid=False))
    ticks = [0, 100_000, 200_000, 300_000]
    fig.update_yaxes(**theme.axis(tickvals=ticks, ticktext=[theme.money(v, compact=True) for v in ticks],
                                  range=[0, df["sales"].max() * 1.15]))
    plot(fig)
    insight(t("chart.months.insight"))
    with st.expander(t("chart.show_table")):
        st.dataframe(df[["label", "sales"]], hide_index=True,
                     column_config={"label": "", "sales": st.column_config.NumberColumn(t("col.sales") + ", $",
                                                                                       format="localized")})


# ---------- 2. CUSTOMERS ----------
def customers():
    page_header(t("customers.title"), t("customers.lead"), t("customers.eyebrow"))

    with st.container(border=True, key="card_call_list"):
        section(t("customers.call_list"), t("customers.call_list_sub"))
        months = st.segmented_control(t("customers.period"), [6, 12, 18, 24], default=12,
                                      format_func=lambda n: t("customers.months", n=n), key="call_months")
        days = int((months or 12) * 30.4)
        sleeping = pd.DataFrame(fetch("/api/stats/sleeping", days=days))
        st.metric(t("customers.count"), theme.count(len(sleeping)))
        if sleeping.empty:
            empty_state(t("customers.none"))
        else:
            sleeping["segment"] = [label("segment", s) for s in sleeping["segment"]]
            sleeping["last_order"] = pd.to_datetime(sleeping["last_order"])
            st.dataframe(
                sleeping[["customer_name", "segment", "last_order", "days_without_orders"]],
                hide_index=True, height=320,
                column_config={
                    "customer_name": t("col.customer"),
                    "segment": t("col.segment"),
                    "last_order": st.column_config.DateColumn(t("col.last_order"), format="YYYY-MM-DD"),
                    "days_without_orders": st.column_config.ProgressColumn(
                        t("col.days"), format="%d", min_value=0,
                        max_value=int(sleeping["days_without_orders"].max())),
                })

    with st.container(border=True, key="card_top"):
        section(t("customers.top"), t("customers.top_sub"))
        n = st.segmented_control(t("customers.top_n"), [5, 10, 20], default=10, key="top_n")
        top = pd.DataFrame(fetch("/api/stats/top-customers", n=n or 10))
        top["segment"] = [label("segment", s) for s in top["segment"]]
        st.dataframe(
            top[["customer_name", "segment", "sales", "share_pct", "profit", "orders"]],
            hide_index=True,
            column_config={
                "customer_name": t("col.customer"),
                "segment": t("col.segment"),
                "sales": st.column_config.NumberColumn(t("col.sales") + ", $", format="localized"),
                "share_pct": st.column_config.ProgressColumn(t("col.share"), format="%.2f%%", min_value=0,
                                                             max_value=float(top["share_pct"].max())),
                "profit": st.column_config.NumberColumn(t("col.profit") + ", $", format="localized"),
                "orders": t("col.orders"),
            })
        top10 = fetch("/api/stats/top-customers", n=10)
        insight(t("customers.top_insight", share=theme.pct(sum(c["share_pct"] for c in top10))))


# ---------- 3. ORDERS ----------
def orders():
    page_header(t("orders.title"), t("orders.lead"), t("orders.eyebrow"))

    all_ = "__all__"
    with st.container(key="row_filters"):
        c1, c2, c3, c4 = st.columns([1, 1, 1.4, 0.8])
    region = c1.selectbox(t("col.region"), [all_] + REGIONS,
                          format_func=lambda v: t("orders.all") if v == all_ else label("region", v))
    category = c2.selectbox(t("col.category"), [all_] + list(SUB_CATEGORIES),
                            format_func=lambda v: t("orders.all") if v == all_ else label("cat", v))
    source = c3.segmented_control(t("col.source"), [all_, "kaggle", "user"], default=all_,
                                  format_func=lambda v: t("orders.all") if v == all_ else label("source", v))
    limit = c4.selectbox(t("orders.rows"), [50, 100, 200, 500])

    params = {"limit": limit}
    if region != all_:
        params["region"] = region
    if category != all_:
        params["category"] = category
    if source not in (all_, None):
        params["source"] = source

    rows = fetch("/api/orders", **params)
    if not rows:
        log.warning("Filter found nothing: %s", params)
        empty_state(t("orders.empty"))
    else:
        df = pd.DataFrame(rows)
        df["order_date"] = pd.to_datetime(df["order_date"])
        df["region"] = [label("region", v) for v in df["region"]]
        df["category"] = [label("cat", v) for v in df["category"]]
        df["sub_category"] = [label("sub", v) for v in df["sub_category"]]
        df["source"] = [label("source", v) for v in df["source"]]
        df["discount"] = df["discount"] * 100
        st.dataframe(
            df[["order_date", "order_id", "customer_name", "region", "category", "sub_category",
                "sales", "quantity", "discount", "profit", "margin_pct", "source"]],
            hide_index=True, height=480,
            column_config={
                "order_date": st.column_config.DateColumn(t("col.date"), format="YYYY-MM-DD"),
                "order_id": t("col.order_id"),
                "customer_name": t("col.customer"),
                "region": t("col.region"),
                "category": t("col.category"),
                "sub_category": t("col.sub_category"),
                "sales": st.column_config.NumberColumn(t("col.sales") + ", $", format="localized"),
                "quantity": t("col.quantity"),
                "discount": st.column_config.NumberColumn(t("col.discount"), format="%d%%"),
                "profit": st.column_config.NumberColumn(t("col.profit") + ", $", format="localized"),
                "margin_pct": st.column_config.NumberColumn(t("col.margin"), format="%.1f%%"),
                "source": t("col.source"),
            })

    mine = fetch("/api/orders", source="user", limit=500)
    if mine:
        with st.expander(t("orders.manage")):
            st.caption(t("orders.manage_hint"))
            options = {o["row_id"]: f"{o['order_id']} · {o['customer_name']} · {theme.money(o['sales'])}"
                       for o in mine}
            chosen = st.selectbox(t("col.order_id"), list(options), format_func=options.get)
            if st.button(t("orders.delete"), icon=":material/delete:"):
                resp = call("DELETE", f"/api/orders/{chosen}")
                if resp.status_code == 204:
                    log.info("Deleted in the UI: %s", options[chosen])
                    refresh()
                    st.toast(t("orders.deleted", order=options[chosen].split(" · ")[0]), icon=":material/check:")
                    st.rerun()
                else:
                    st.error(t("orders.delete_failed", detail=resp.json().get("detail")))


# ---------- 4. NEW ORDER + DISCOUNT CHECK ----------
@st.cache_data(show_spinner=False, max_entries=512)
def predict(category, sub_category, sales, discount):
    """Loss risk for one line. Same inputs -> cached answer, so the slider feels instant."""
    resp = call("POST", "/api/predict/loss", json={
        "category": category, "sub_category": sub_category, "sales": sales, "discount": discount})
    return resp.status_code, resp.json()


def apply_discount(value):
    st.session_state["new_discount"] = value


def new_order():
    page_header(t("new.title"), t("new.lead"), t("new.eyebrow"))
    # the first view tells the story: a chair with 30 % off – the check warns and offers a safe discount
    st.session_state.setdefault("new_discount", 30)

    with st.container(key="row_stack_order"):
        form_col, check_col = st.columns([1.35, 1], gap="large")

    with form_col, st.container(border=True, key="card_form"):
        section(t("new.section_customer"))
        customers_list = fetch("/api/customers")
        names = {c["customer_id"]: c["customer_name"] for c in customers_list}
        customer = st.selectbox(t("new.customer"), list(names), format_func=lambda i: f"{names[i]} · {i}")
        c1, c2 = st.columns(2)
        order_date = c1.date_input(t("new.date"), value=dt.date(2017, 12, 30), format="YYYY-MM-DD")
        region = c2.selectbox(t("new.region"), REGIONS, format_func=lambda v: label("region", v))

        st.markdown('<div style="height:.5rem"></div>', unsafe_allow_html=True)
        section(t("new.section_product"))
        category = st.segmented_control(t("new.category"), list(SUB_CATEGORIES), default="Furniture",
                                        format_func=lambda v: label("cat", v), key="new_category")
        category = category or "Furniture"
        options = SUB_CATEGORIES[category]
        sub_category = st.selectbox(t("new.sub_category"), options, index=options.index("Chairs") if "Chairs" in options else 0,
                                    format_func=lambda v: label("sub", v), key=f"new_sub_{category}")
        c1, c2 = st.columns(2)
        sales = c1.number_input(t("new.sales"), min_value=0.0, value=450.0, step=10.0)
        quantity = c2.number_input(t("new.quantity"), min_value=1, value=1, step=1)
        discount_pct = st.slider(t("new.discount"), min_value=0, max_value=80, step=5, key="new_discount",
                                 format="%d" + theme.pct_suffix().replace("%", "%%"))
        inline_risk(category, sub_category, sales, discount_pct)
        profit = st.number_input(t("new.profit"), value=None, step=10.0, help=t("new.profit_help"))
        save = st.button(t("new.save"), type="primary", icon=":material/check:", width="stretch")

    with check_col, st.container(border=True, key="card_check"):
        section(t("new.check_title"), t("new.check_sub"))
        if sales <= 0:
            empty_state(t("new.check_empty"))
        else:
            discount_check(category, sub_category, sales, discount_pct)

    if save:
        body = {
            "customer_id": customer, "order_date": order_date.isoformat(), "region": region,
            "category": category, "sub_category": sub_category, "sales": sales, "quantity": quantity,
            "discount": discount_pct / 100, "profit": profit,
        }
        resp = call("POST", "/api/orders", json=body)
        with form_col:
            if resp.status_code == 201:
                order = resp.json()
                log.info("Added in the UI: %s for %s", order["order_id"], order["customer_name"])
                refresh()
                st.success(t("new.saved", order=order["order_id"], customer=order["customer_name"]),
                           icon=":material/check_circle:")
            elif resp.status_code == 422:
                show_validation_errors(resp)
            else:
                st.error(t("error.api_status", code=resp.status_code, detail=resp.json().get("detail")))


def inline_risk(category, sub_category, sales, discount_pct):
    """One line under the slider, shown only when the risk card is stacked below the form (tablet portrait):
    the rep sees the effect of the slider without scrolling."""
    if sales <= 0:
        return
    status, result = predict(category, sub_category, sales, discount_pct / 100)
    if status != 200:
        return
    tk = theme.tokens()
    kind = "crit" if result["warning"] else "good"
    title = t("risk.high") if result["warning"] else t("risk.ok")
    icon = theme.ICONS["warn" if result["warning"] else "ok"]
    st.markdown(f"""<div class="sra-inline-risk" role="status"
 style="--bg:{tk[kind + '_bg']};--fg:{tk[kind + '_fg']};--line:{tk[kind + '_line']}">
{icon}<b>{title}</b><span>{t("risk.score")} {theme.share(result["risk"])}</span></div>""", unsafe_allow_html=True)


def discount_check(category, sub_category, sales, discount_pct):
    tk = theme.tokens()
    status, result = predict(category, sub_category, sales, discount_pct / 100)
    if status != 200:
        st.error(t("error.api_status", code=status, detail=result.get("detail")))
        return

    warning, risk, threshold = result["warning"], result["risk"], result["threshold"]
    kind = "crit" if warning else "good"
    title = t("risk.high") if warning else t("risk.ok")
    icon = theme.ICONS["warn" if warning else "ok"]
    safe = result["safe_discount"]
    safe_text = t("risk.safe", value=theme.share(safe)) if safe is not None else t("risk.no_safe")
    st.markdown(f"""
<div class="sra-risk" role="status" style="--bg:{tk[kind + '_bg']};--fg:{tk[kind + '_fg']};--line:{tk[kind + '_line']}">
  <div class="sra-risk-head">{icon}<span>{title}</span></div>
  <div class="sra-risk-score"><span>{t("risk.score")}</span><strong>{theme.share(risk)}</strong></div>
  <div class="sra-meter" aria-hidden="true">
    <div class="sra-meter-fill" style="width:{max(risk, 0.02) * 100:.0f}%"></div>
    <div class="sra-meter-mark" style="left:calc({threshold * 100:.0f}% - 1px)"></div>
  </div>
  <div class="sra-meter-legend">{t("risk.threshold", value=theme.share(threshold))}</div>
  <div class="sra-risk-safe">{safe_text}</div>
</div>""", unsafe_allow_html=True)

    if warning and safe is not None and safe * 100 < discount_pct:
        st.button(t("risk.apply", value=theme.share(safe)), icon=":material/auto_fix_high:",
                  on_click=apply_discount, args=(int(round(safe * 100)),), width="stretch")

    risk_curve(result["steps"], threshold, discount_pct / 100, risk)
    st.markdown(f'<div class="sra-foot">{t("risk.footnote", recall=theme.share(result["recall"]))}</div>',
                unsafe_allow_html=True)


def risk_curve(steps, threshold, current_discount, current_risk):
    """Risk at each discount step: shows where the 'cliff' is and where the user stands."""
    tk = theme.tokens()
    x = [s["discount"] * 100 for s in steps]
    y = [s["risk"] for s in steps]
    colors = [tk["loss"] if r >= threshold else tk["profit"] for r in y]

    st.markdown(f'<p class="sra-sub" style="margin-top:1rem">{t("risk.curve")}</p>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines+markers",
        line=dict(color=tk["axis"], width=2),
        marker=dict(size=9, color=colors, line=dict(color=tk["surface"], width=2)),
        customdata=[theme.share(r) for r in y],
        hovertemplate="%{x:.0f}" + theme.pct_suffix() + " → %{customdata}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(                     # the user's own discount, ringed
        x=[current_discount * 100], y=[current_risk], mode="markers",
        marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(color=tk["text"], width=2)),
        hovertemplate=f'{t("risk.curve_current")}: {theme.share(current_discount)} → {theme.share(current_risk)}<extra></extra>',
    ))
    fig.add_hline(y=threshold, line=dict(color=tk["text_2"], width=1.5, dash="6px,4px"),
                  annotation_text=f'{t("risk.curve_threshold")} {theme.share(threshold)}',
                  annotation_position="top right", annotation_font=dict(color=tk["text_2"], size=12))
    fig.update_layout(**theme.chart_layout(height=210, margin=dict(l=4, r=8, t=8, b=4)))
    fig.update_xaxes(**theme.axis(ticksuffix=theme.pct_suffix(), tickvals=[0, 10, 20, 30, 40, 50], tickangle=0, showgrid=False,
                                  range=[-3, 53]))
    fig.update_yaxes(**theme.axis(range=[-0.02, 1.05], tickvals=[0, 0.5, 1],
                                  ticktext=[theme.share(v) for v in (0, 0.5, 1)]))
    plot(fig)
