import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="VELOOP | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# DATA LOADING (original path preserved; extra fallbacks added)
# ============================================================
APP_DIR = Path(__file__).resolve().parent
BASE_DIR = APP_DIR.parent
DATA_DIRS = [
    BASE_DIR / "data" / "processed",   # original location
    APP_DIR / "data" / "processed",
    APP_DIR / "data",
    APP_DIR,
]


@st.cache_data
def load_data(filename):
    for d in DATA_DIRS:
        p = d / filename
        if p.exists():
            return pd.read_csv(p)
    return pd.DataFrame()


users = load_data("users.csv")
daily_activity = load_data("daily_activity.csv")
daily = daily_activity
sessions = load_data("sessions.csv")
tasks = load_data("task_activity.csv")
events = load_data("feature_events.csv")
features = load_data("feature_usage.csv")
milestones = load_data("milestones.csv")

# ============================================================
# THEME
# ============================================================
THEMES = {
    "Light": dict(bg="#f6f7fb", card="#ffffff", text="#0f172a", muted="#64748b",
                  border="#e2e8f0", shadow="0 1px 3px rgba(15,23,42,.06), 0 4px 14px rgba(15,23,42,.04)",
                  side="#ffffff", accent="#4f46e5", grid="#eef2f7",
                  seq=["#4f46e5", "#06b6d4", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]),
    "Dark": dict(bg="#0b1220", card="#131c2f", text="#f1f5f9", muted="#94a3b8",
                 border="#233149", shadow="0 1px 3px rgba(0,0,0,.35), 0 6px 18px rgba(0,0,0,.25)",
                 side="#0e1627", accent="#818cf8", grid="#1f2b42",
                 seq=["#818cf8", "#22d3ee", "#34d399", "#fbbf24", "#f87171", "#a78bfa"]),
}

if "theme" not in st.session_state:
    st.session_state["theme"] = "Light"

NAV = {
    "📈  Executive Overview": "Executive Overview",
    "👥  User Engagement": "User Engagement",
    "✅  Task Performance": "Task Performance",
    "🧩  Feature Usage": "Feature Usage",
    "🎁  Product Activity": "Product Activity",
    "🛡️  Data Quality": "Data Quality",
}

# ---------------- Sidebar (theme toggle first so CSS matches) ----------------
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="logo">V</div><div><div class="brand-t">VELOOP</div>'
        '<div class="brand-s">Rewards Analytics</div></div></div>', unsafe_allow_html=True)
    st.radio("Appearance", ["Light", "Dark"], key="theme", horizontal=True)
    nav_label = st.radio("NAVIGATION", list(NAV.keys()), label_visibility="collapsed")
    st.markdown(
        '<div class="side-foot"><b>Data source</b><br>Simulated datasets (processed CSV files)'
        '<br><br><b>Dashboard version</b><br>v2.0 · VELOOP Rewards Analytics · 2026</div>',
        unsafe_allow_html=True)

page = NAV[nav_label]
T = THEMES[st.session_state["theme"]]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root {{ --bg:{T['bg']}; --card:{T['card']}; --text:{T['text']}; --muted:{T['muted']};
        --border:{T['border']}; --accent:{T['accent']}; --shadow:{T['shadow']}; }}
html, body, .stApp, [class*="css"] {{ font-family:'Inter',system-ui,sans-serif; }}
.stApp {{ background:var(--bg); color:var(--text); }}
header[data-testid="stHeader"] {{ background:transparent; }}
/* Keep the sidebar toggle easy to find in both expanded and collapsed states. */
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapseButton"],
button[data-testid="stExpandSidebarButton"],
button[aria-label="Expand sidebar"] {{
    visibility:visible !important;
    opacity:1 !important;
    z-index:1000 !important;
}}
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="collapsedControl"] button,
[data-testid="stSidebarCollapseButton"] button,
button[data-testid="stExpandSidebarButton"],
button[aria-label="Expand sidebar"],
button[data-testid="stSidebarCollapsedControl"],
button[data-testid="collapsedControl"],
button[data-testid="stSidebarCollapseButton"] {{
    min-width:44px !important;
    min-height:44px !important;
    color:#fff !important;
    background:{T['accent']} !important;
    border:2px solid #fff !important;
    border-radius:0 10px 10px 0 !important;
    box-shadow:0 2px 10px rgba(15,23,42,.22) !important;
    opacity:1 !important;
}}
[data-testid="stSidebarCollapsedControl"] svg,
[data-testid="collapsedControl"] svg,
[data-testid="stSidebarCollapseButton"] svg,
button[data-testid="stExpandSidebarButton"] svg,
button[aria-label="Expand sidebar"] svg {{
    color:#fff !important;
    fill:#fff !important;
}}
.block-container {{ padding:2rem 2.2rem 3rem; max-width:1400px; }}
h1,h2,h3,h4,p,span,label,li,div[data-testid="stMarkdownContainer"] {{ color:var(--text); }}
[data-testid="stSidebar"], [data-testid="stSidebar"]>div:first-child {{
    background:{T['side']} !important; border-right:1px solid var(--border); }}
[data-testid="stSidebar"] * {{ color:var(--text); }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
    padding:.55rem .75rem; border-radius:10px; width:100%; margin-bottom:2px; cursor:pointer; }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background:{T['grid']}; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background:{T['accent']}22; font-weight:600; }}
.brand {{ display:flex; gap:.7rem; align-items:center; margin:.2rem 0 1.2rem; }}
.logo {{ width:38px; height:38px; border-radius:11px; display:flex; align-items:center; justify-content:center;
        background:linear-gradient(135deg,{T['seq'][0]},{T['seq'][1]}); color:#fff !important; font-weight:700; font-size:1.2rem; }}
.brand-t {{ font-weight:700; letter-spacing:.08em; font-size:1.1rem; }}
.brand-s {{ color:var(--muted) !important; font-size:.78rem; }}
.side-foot {{ margin-top:1.5rem; padding-top:1rem; border-top:1px solid var(--border);
             font-size:.76rem; color:var(--muted) !important; line-height:1.5; }}
.side-foot * {{ color:var(--muted) !important; }}
.page-title {{ font-size:1.8rem; font-weight:700; margin:0; letter-spacing:-.02em; }}
.page-sub {{ color:var(--muted) !important; margin:.15rem 0 1.4rem; font-size:.95rem; }}
.kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin-bottom:18px; }}
.kpi {{ background:var(--card); border:1px solid var(--border); border-radius:14px; padding:16px 18px;
       box-shadow:var(--shadow); min-width:0; border-top:3px solid var(--accent); }}
.kpi-l {{ font-size:.74rem; text-transform:uppercase; letter-spacing:.06em; color:var(--muted) !important; font-weight:600; }}
.kpi-v {{ font-size:1.75rem; font-weight:700; margin-top:4px; line-height:1.15; overflow-wrap:anywhere; }}
.kpi-s {{ font-size:.76rem; color:var(--muted) !important; margin-top:2px; }}
.sec {{ font-size:1.05rem; font-weight:600; margin:1.2rem 0 .5rem; }}
.note {{ background:var(--card); border:1px solid var(--border); border-left:4px solid var(--accent);
        border-radius:10px; padding:.8rem 1rem; font-size:.9rem; margin:.6rem 0; box-shadow:var(--shadow); }}
.note * {{ color:var(--text) !important; }}
[data-testid="stPlotlyChart"] {{ background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:6px; box-shadow:var(--shadow); width:100%; overflow:hidden; }}
[data-testid="stDataFrame"] {{ border:1px solid var(--border); border-radius:12px; overflow:hidden; width:100%; }}
.tbl-wrap {{ background:var(--card); border:1px solid var(--border); border-radius:12px; overflow:auto;
            max-height:480px; box-shadow:var(--shadow); width:100%; }}
.vt {{ width:100%; border-collapse:collapse; font-size:.86rem; }}
.vt th {{ position:sticky; top:0; background:var(--card); color:var(--muted) !important; text-align:left;
         padding:10px 14px; font-weight:600; font-size:.74rem; text-transform:uppercase;
         letter-spacing:.05em; border-bottom:1px solid var(--border); white-space:nowrap; }}
.vt td {{ padding:9px 14px; color:var(--text) !important; border-top:1px solid var(--border); }}
.vt tr:hover td {{ background:{T['grid']}; }}
hr {{ border-color:var(--border); }}
@media (max-width:992px) {{ .block-container {{ padding:1.4rem 1.2rem 2rem; }} }}
@media (max-width:768px) {{
  .block-container {{ padding:1rem .75rem 2rem; }}
  .page-title {{ font-size:1.4rem; }}
  .kpi-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }}
  .kpi {{ padding:12px; }} .kpi-v {{ font-size:1.3rem; }}
  [data-testid="stHorizontalBlock"] {{ flex-wrap:wrap; }}
  [data-testid="stColumn"] {{ min-width:100% !important; }}
}}
@media (max-width:420px) {{ .kpi-grid {{ grid-template-columns:1fr; }} }}
</style>
""", unsafe_allow_html=True)


# ============================================================
# UI HELPERS
# ============================================================
def header(title, subtitle):
    st.markdown(f'<div class="page-title">{title}</div><div class="page-sub">{subtitle}</div>',
                unsafe_allow_html=True)


def kpis(items):
    html = "".join(
        f'<div class="kpi"><div class="kpi-l">{l}</div><div class="kpi-v">{v}</div>'
        f'{f"<div class=kpi-s>{s}</div>" if s else ""}</div>' for l, v, s in items)
    st.markdown(f'<div class="kpi-grid">{html}</div>', unsafe_allow_html=True)


def section(text):
    st.markdown(f'<div class="sec">{text}</div>', unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def style(fig, height=340, legend=False):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=T["text"], size=12),
        showlegend=legend, colorway=T["seq"], hoverlabel=dict(font_size=12),
        legend=dict(orientation="h", y=-0.15),
    )
    ax = dict(gridcolor=T["grid"], linecolor=T["border"], title=None, automargin=True,
              tickfont=dict(color=T["text"]), zerolinecolor=T["grid"])
    fig.update_xaxes(**ax)
    fig.update_yaxes(**ax)
    fig.update_layout(legend_font_color=T["text"])
    return fig


def _stretch(fn, *a, **kw):
    """Use the new width='stretch' API, falling back for older Streamlit."""
    try:
        return fn(*a, width="stretch", **kw)
    except TypeError:
        return fn(*a, use_container_width=True, **kw)


def show(fig):
    _stretch(st.plotly_chart, fig, theme=None, config={"displaylogo": False})


def line(series, name="Value", height=320):
    df = series.reset_index()
    df.columns = ["x", name]
    fig = px.line(df, x="x", y=name, markers=len(df) < 40)
    fig.update_traces(line=dict(width=2.5, color=T["seq"][0]), fill="tozeroy",
                      fillcolor=T["seq"][0] + "1f")
    return style(fig, height)


def bar(series, name="Value", horizontal=False, height=340):
    df = series.reset_index()
    df.columns = ["label", name]
    if horizontal:
        df = df.sort_values(name)
        fig = px.bar(df, x=name, y="label", orientation="h", text=name)
    else:
        fig = px.bar(df, x="label", y=name, text=name)
    fig.update_traces(marker_color=T["seq"][0], texttemplate="%{text:,}", textposition="outside",
                      cliponaxis=False, marker_cornerradius=6)
    return style(fig, height)


def donut(series, height=340):
    df = series.reset_index()
    df.columns = ["label", "count"]
    fig = px.pie(df, names="label", values="count", hole=0.62, color_discrete_sequence=T["seq"])
    fig.update_traces(textinfo="percent", marker=dict(line=dict(color=T["card"], width=2)))
    return style(fig, height, legend=True)


def table(df, **kw):
    html = df.to_html(index=False, border=0, classes="vt", escape=True).replace("\n", "")
    st.markdown(f'<div class="tbl-wrap">{html}</div>', unsafe_allow_html=True)


def has(df, *cols):
    return (not df.empty) and all(c in df.columns for c in cols)


def missing_data(msg="Required dataset or columns are not available."):
    note(f"⚠️ {msg}")


# ============================================================
# PAGES
# ============================================================
if page == "Executive Overview":
    header("Executive Overview", "Platform performance at a glance")

    total_users = users["user_id"].nunique() if not users.empty else 0
    active_users = daily["user_id"].nunique() if not daily.empty else 0
    total_sessions = sessions["session_id"].nunique() if not sessions.empty else 0
    total_events = events["event_id"].nunique() if not events.empty else 0
    avg_duration = sessions["session_duration_seconds"].mean() / 60 if not sessions.empty else 0

    kpis([
        ("Total Users", f"{total_users:,}", None),
        ("Active Users", f"{active_users:,}", "Users with daily activity"),
        ("Total Sessions", f"{total_sessions:,}", None),
        ("Total Events", f"{total_events:,}", None),
        ("Avg. Raw Session Duration", f"{avg_duration:.2f} min", "From raw sessions"),
        ("Available Features", f"{len(features):,}", None),
    ])

    c1, c2 = st.columns(2)
    with c1:
        section("Daily Active Users")
        if has(daily, "activity_date", "user_id"):
            show(line(daily.groupby("activity_date")["user_id"].nunique(), "Active users"))
    with c2:
        section("Task Status Distribution")
        if has(tasks, "task_status"):
            show(donut(tasks["task_status"].value_counts()))

    c3, c4 = st.columns(2)
    with c3:
        section("Top Features by Events")
        if has(features, "feature_name", "total_events"):
            top = features.sort_values("total_events", ascending=False).head(8)
            show(bar(top.set_index("feature_name")["total_events"], "Events", horizontal=True))
    with c4:
        section("Sessions by Status")
        if has(sessions, "session_status"):
            show(donut(sessions["session_status"].value_counts()))

    section("Insights")
    if has(tasks, "task_status"):
        rate = (tasks["task_status"] == "Completed").mean() * 100
        note(f"Overall task completion rate is <b>{rate:.1f}%</b> across {len(tasks):,} task records.")
    if has(features, "feature_name", "total_events"):
        tf = features.sort_values("total_events", ascending=False).iloc[0]
        note(f"Most used feature: <b>{tf['feature_name']}</b> with {int(tf['total_events']):,} events.")
    if has(daily, "activity_date", "user_id"):
        d = daily.groupby("activity_date")["user_id"].nunique()
        note(f"Peak daily active users: <b>{int(d.max()):,}</b> on <b>{d.idxmax()}</b>.")

    section("Dataset Snapshot")
    snap = pd.DataFrame([
        {"Dataset": n, "Rows": len(df), "Columns": len(df.columns)}
        for n, df in {"Users": users, "Daily Activity": daily, "Sessions": sessions,
                      "Task Activity": tasks, "Feature Events": events,
                      "Feature Usage": features, "Milestones": milestones}.items()])
    table(snap)

    note("Transaction-level Rewards, Wallet, Withdrawals and Referral metrics need additional source data. "
         "See Product Activity for the simulated activity signals available in the supplied files.")

elif page == "User Engagement":
    header("User Engagement", "Analyze daily user activity and session behaviour")

    if not has(daily_activity, "activity_date", "user_id", "session_duration_minutes", "event_count"):
        missing_data("daily_activity.csv not found or missing expected columns.")
    else:
        dau = daily_activity.groupby("activity_date")["user_id"].nunique()
        avg_duration = daily_activity["session_duration_minutes"].mean()
        active_days = daily_activity["activity_date"].nunique()
        total_events = daily_activity["event_count"].sum()
        avg_events = daily_activity["event_count"].mean()

        kpis([
            ("Daily Active Users (Average)", f"{round(dau.mean()):,}", None),
            ("Avg. Daily Session Duration", f"{avg_duration:.2f} min", None),
            ("Active Dates", f"{active_days:,}", None),
            ("Total User Events", f"{int(total_events):,}", None),
            ("Avg. Events per Active Day", f"{avg_events:.2f}", None),
        ])

        section("Daily Active Users Trend")
        show(line(dau, "Active users"))

        section("Daily Session Duration Trend")
        dur = daily_activity.groupby("activity_date")["session_duration_minutes"].mean()
        show(line(dur, "Avg. minutes"))

        section("Weekly Active Users Trend")
        wd = daily_activity.copy()
        wd["activity_date"] = pd.to_datetime(wd["activity_date"])
        wau = wd.groupby(wd["activity_date"].dt.to_period("W"))["user_id"].nunique()
        wau = wau.iloc[:-1]  # last (partial) week excluded, as in original logic
        wau.index = wau.index.astype(str)
        show(bar(wau, "Weekly active users"))
        note("The most recent (partial) week is excluded from the weekly trend.")

elif page == "Task Performance":
    header("Task Performance", "Task completion and failure analytics")

    if not has(tasks, "task_status"):
        missing_data("task_activity.csv not found or missing expected columns.")
    else:
        status_counts = tasks["task_status"].value_counts()
        total_tasks = len(tasks)
        completed = int(status_counts.get("Completed", 0))
        failed = int(status_counts.get("Failed", 0))
        abandoned = int(status_counts.get("Abandoned", 0))
        pending = int(status_counts.get("Pending", 0))
        completion_rate = (completed / total_tasks * 100) if total_tasks else 0

        kpis([
            ("Total Tasks", f"{total_tasks:,}", None),
            ("Completed Tasks", f"{completed:,}", None),
            ("Failed Tasks", f"{failed:,}", None),
            ("Abandoned Tasks", f"{abandoned:,}", None),
            ("Pending Tasks", f"{pending:,}", None),
            ("Completion Rate", f"{completion_rate:.1f}%", None),
        ])

        c1, c2 = st.columns(2)
        with c1:
            section("Task Status Distribution")
            show(bar(status_counts, "Tasks"))
        with c2:
            section("Task Failure Reasons")
            if "failure_reason" in tasks.columns:
                fr = tasks[tasks["task_status"] == "Failed"]["failure_reason"].value_counts()
                if fr.empty:
                    note("No failed tasks with a recorded failure reason.")
                else:
                    show(bar(fr, "Failed tasks", horizontal=True))
                    note("Failure reasons shown for tasks with status “Failed”.")

elif page == "Feature Usage":
    header("Feature Usage", "Analyze feature adoption and user activity")

    if not has(features, "feature_name", "total_events"):
        missing_data("feature_usage.csv not found or missing expected columns.")
    else:
        total_features = features["feature_name"].nunique()
        total_events = int(features["total_events"].sum())
        unique_users = events["user_id"].nunique() if has(events, "user_id") else 0
        ranked = features.sort_values("total_events", ascending=False)
        top_feature = ranked.iloc[0]["feature_name"]

        kpis([
            ("Available Features", f"{total_features:,}", None),
            ("Total Feature Events", f"{total_events:,}", None),
            ("Unique Users", f"{unique_users:,}", "From feature events"),
            ("Most Used Feature", str(top_feature), None),
        ])

        section("Feature Usage Ranking")
        show(bar(ranked.set_index("feature_name")["total_events"], "Total events",
                 horizontal=True, height=max(340, 28 * len(ranked) + 60)))

        if "unique_users" in features.columns:
            section("Unique Users by Feature")
            show(bar(features.sort_values("unique_users", ascending=False)
                     .set_index("feature_name")["unique_users"], "Unique users"))

        section("Feature Performance Table")
        table(ranked)
        note(f"Most used feature: <b>{top_feature}</b>")

elif page == "Product Activity":
    header("Product Activity", "Available rewards signals and data coverage")
    note("All figures on this page come from supplied simulated datasets. They describe recorded activity signals only; they do not represent actual VELOOP transactions, balances, payouts, or business performance.")

    reward_event_count = None
    if has(events, "reward_related_flag"):
        reward_event_count = int(
            events["reward_related_flag"].astype(str).str.strip().str.lower().eq("yes").sum()
        )

    reward_claim_rows = None
    reward_claim_users = None
    if has(daily, "daily_reward_claimed"):
        claim_mask = daily["daily_reward_claimed"].astype(str).str.strip().str.lower().eq("yes")
        reward_claim_rows = int(claim_mask.sum())
        reward_claim_users = int(daily.loc[claim_mask, "user_id"].nunique()) if "user_id" in daily.columns else None

    kpis([
        ("Reward-Related Events", f"{reward_event_count:,}" if reward_event_count is not None else "Unavailable",
         "Simulated event flag"),
        ("Daily Reward-Claim Records", f"{reward_claim_rows:,}" if reward_claim_rows is not None else "Unavailable",
         "Rows marked Yes; not payout transactions"),
        ("Users With a Claim Record", f"{reward_claim_users:,}" if reward_claim_users is not None else "Unavailable",
         "Distinct users in claim-marked rows"),
    ])

    if has(daily, "activity_date", "reward_activity_count"):
        reward_daily = daily.copy()
        reward_daily["activity_date"] = pd.to_datetime(reward_daily["activity_date"], errors="coerce")
        reward_daily["reward_activity_count"] = pd.to_numeric(reward_daily["reward_activity_count"], errors="coerce")
        reward_daily = reward_daily.dropna(subset=["activity_date", "reward_activity_count"])
        if not reward_daily.empty:
            trend = reward_daily.groupby("activity_date")["reward_activity_count"].sum()
            section("Recorded Reward Activity Trend")
            show(line(trend, "Reward activity signals"))
            note("This trend sums the simulated reward_activity_count field. It does not indicate reward value, wallet credit, or successful payout.")
    elif reward_event_count is None:
        missing_data("Reward activity fields are unavailable in the processed datasets.")

    section("Coverage for Requested Business Areas")
    coverage = []
    signal_fields = [
        ("Referral activity", "referral_activity_count", "referral_activity"),
        ("Wallet activity", "wallet_activity_count", "wallet_activity"),
    ]
    for label, count_column, flag_column in signal_fields:
        if count_column in daily.columns:
            recorded = pd.to_numeric(daily[count_column], errors="coerce").dropna()
            if not recorded.empty:
                coverage.append({
                    "Area": label,
                    "Available signal": count_column,
                    "Status": f"{int(recorded.gt(0).sum()):,} rows with activity; simulated signal only",
                })
                continue
        if flag_column not in daily.columns and count_column not in daily.columns:
            coverage.append({"Area": label, "Available signal": "No matching field", "Status": "Data unavailable"})
            continue
        if flag_column in daily.columns:
            flags = daily[flag_column].astype(str).str.strip().str.lower()
            known = flags.isin({"yes", "no"})
            yes_rows = int(flags.eq("yes").sum())
            known_rows = int(known.sum())
            if known_rows:
                coverage.append({
                    "Area": label,
                    "Available signal": flag_column,
                    "Status": f"{yes_rows:,} of {known_rows:,} rows marked Yes; simulated flag only",
                })
            else:
                coverage.append({"Area": label, "Available signal": flag_column, "Status": "Field is present but contains no Yes/No values"})
        else:
            coverage.append({"Area": label, "Available signal": count_column, "Status": "Field is present but contains no recorded values"})

    withdrawal_fields = [column for column in daily.columns if "withdraw" in column.lower()]
    coverage.append({
        "Area": "Withdrawals",
        "Available signal": ", ".join(withdrawal_fields) if withdrawal_fields else "No withdrawal dataset or field",
        "Status": "Data unavailable" if not withdrawal_fields else "Field available; business definition requires verification",
    })
    coverage.append({
        "Area": "Reward value / wallet credits",
        "Available signal": "No transaction amount or balance fields",
        "Status": "Data unavailable",
    })
    table(pd.DataFrame(coverage))
    note("To calculate conversions, balances, reward value, or withdrawals, the project needs transaction-level records and confirmed business definitions. No missing business metrics are estimated.")

elif page == "Data Quality":
    header("Data Quality", "Dataset profiling and data quality monitoring")

    datasets = {
        "Users": users, "Daily Activity": daily, "Sessions": sessions,
        "Task Activity": tasks, "Feature Events": events,
        "Feature Usage": features, "Milestones": milestones,
    }

    # These checks describe only the data properties shown here. Missing values
    # can be expected for optional fields, so they are surfaced for review rather
    # than automatically treated as defects.
    quality_rows = []
    for name, df in datasets.items():
        cell_count = len(df) * len(df.columns)
        missing_count = int(df.isna().sum().sum())
        duplicate_count = int(df.duplicated().sum()) if not df.empty else 0
        missing_pct = (missing_count / cell_count * 100) if cell_count else 0.0
        status = "No rows loaded" if df.empty else (
            "Review" if missing_count or duplicate_count else "Profile clean"
        )
        quality_rows.append({
            "Dataset": name,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing Values": missing_count,
            "Missing Cells (%)": f"{missing_pct:.2f}%" if cell_count else "—",
            "Duplicate Rows": duplicate_count,
            "Profile Status": status,
        })
    quality_df = pd.DataFrame(quality_rows)

    total_cells = sum(len(df) * len(df.columns) for df in datasets.values())
    total_missing = int(quality_df["Missing Values"].sum())
    total_missing_pct = total_missing / total_cells * 100 if total_cells else 0.0

    kpis([
        ("Datasets With Rows", f"{sum(not df.empty for df in datasets.values()):,} / {len(datasets):,}", None),
        ("Total Records", f"{int(quality_df['Rows'].sum()):,}", None),
        ("Missing Values", f"{total_missing:,}", f"{total_missing_pct:.2f}% of all cells"),
        ("Exact Duplicate Rows", f"{int(quality_df['Duplicate Rows'].sum()):,}", None),
    ])

    section("Dataset Quality Summary")
    table(quality_df)
    note("Profile Status uses a simple, visible rule: Profile clean means no missing cells and no exact duplicate rows; Review means at least one was found; No rows loaded means the CSV was unavailable or had no rows. Missingness may be expected in optional fields. This is a profiling summary, not a certification of overall data quality.")

    c1, c2 = st.columns(2)
    with c1:
        section("Missing Values by Dataset")
        mc = quality_df[quality_df["Missing Values"] > 0].set_index("Dataset")["Missing Values"]
        if mc.empty:
            note("✅ No missing values found in the loaded datasets.")
        else:
            show(bar(mc, "Missing values", horizontal=True))
    with c2:
        section("Missing Values by Column")
        missing_interpretations = {
            ("Task Activity", "task_completed_at"): "Status-aligned; confirm rule",
            ("Task Activity", "failure_reason"): "Conditional; aligns with task status",
            ("Users", "referral_source_detail"): "Conditional; aligns with Referral source",
            ("Users", "last_login_datetime"): "Conditional; missing only for pending verification",
            ("Sessions", "exit_feature"): "Required field missing",
            ("Milestones", "session_id"): "Registration-aligned; confirm rule",
        }
        details = []
        for name, df in datasets.items():
            if df.empty:
                continue
            for column, count in df.isna().sum().items():
                if count > 0:
                    pct = count / len(df) * 100
                    details.append({
                        "Dataset": name, "Column": column,
                        "Missing Values": int(count), "Rows Missing (%)": f"{pct:.2f}%",
                        "Interpretation": missing_interpretations.get(
                            (name, column), "Needs review"
                        ),
                    })
        if details:
            table(pd.DataFrame(details).sort_values("Missing Values", ascending=False))
            note("Interpretations use source workbook definitions where available. Required-field gaps are review findings; conditional null patterns are not auto-filled. Fields marked Needs review lack a confirmed rule.")
        else:
            note("✅ All columns in loaded datasets are complete.")

    section("Validation Checks")
    checks = []

    def add_check(name, affected, recommendation):
        affected = int(affected)
        checks.append({
            "Check": name,
            "Affected Records": affected,
            "Result": "Pass" if affected == 0 else "Review",
            "Recommended Action": "No action indicated by this check." if affected == 0 else recommendation,
        })

    def check_unique(dataset_name, df, column):
        if column not in df.columns:
            checks.append({"Check": f"Unique {dataset_name}.{column}", "Affected Records": "—",
                           "Result": "Pending verification", "Recommended Action": "Expected key column is unavailable."})
            return
        non_null = df[column].dropna()
        add_check(f"Unique {dataset_name}.{column}", non_null.duplicated(keep=False).sum(),
                  "Review repeated identifiers before using this field as a record key.")

    def check_reference(source_name, source_df, source_column, target_name, target_df, target_column):
        label = f"{source_name}.{source_column} references {target_name}.{target_column}"
        if source_column not in source_df.columns or target_column not in target_df.columns or target_df.empty:
            checks.append({"Check": label, "Affected Records": "—", "Result": "Pending verification",
                           "Recommended Action": "Required source or reference column is unavailable."})
            return
        source_values = source_df[source_column].dropna()
        target_values = set(target_df[target_column].dropna())
        add_check(label, (~source_values.isin(target_values)).sum(),
                  "Check whether the missing parent records should be restored or filtered.")

    def check_session_user_consistency(dataset_name, df):
        label = f"{dataset_name}.user_id matches its Sessions user_id"
        required = {"session_id", "user_id"}
        if not required.issubset(df.columns) or not required.issubset(sessions.columns) or sessions.empty:
            checks.append({"Check": label, "Affected Records": "—", "Result": "Pending verification",
                           "Recommended Action": "Required user or session columns are unavailable."})
            return
        source = df[["session_id", "user_id"]].dropna()
        session_owners = sessions[["session_id", "user_id"]].dropna().drop_duplicates("session_id")
        matched = source.merge(
            session_owners, on="session_id", how="inner",
            suffixes=("_source", "_session"), validate="many_to_one",
        )
        affected = matched["user_id_source"] != matched["user_id_session"]
        add_check(label, affected.sum(),
                  "Review records whose user differs from the owner of the referenced session.")

    # Candidate record keys are explicit in these processed CSV schemas.
    check_unique("Users", users, "user_id")
    check_unique("Sessions", sessions, "session_id")
    check_unique("Task Activity", tasks, "activity_id")
    check_unique("Feature Events", events, "event_id")
    check_unique("Feature Usage", features, "feature_name")

    # Foreign-key checks use matching user_id and session_id fields present in the files.
    for dataset_name, df in [("Daily Activity", daily), ("Sessions", sessions),
                             ("Task Activity", tasks), ("Feature Events", events),
                             ("Milestones", milestones)]:
        check_reference(dataset_name, df, "user_id", "Users", users, "user_id")
    for dataset_name, df in [("Task Activity", tasks), ("Feature Events", events),
                             ("Milestones", milestones)]:
        check_reference(dataset_name, df, "session_id", "Sessions", sessions, "session_id")
        check_session_user_consistency(dataset_name, df)

    # These rules are declared in the supplied workbook data dictionaries.
    if "exit_feature" in sessions.columns:
        add_check("Required Sessions.exit_feature is populated", sessions["exit_feature"].isna().sum(),
                  "Review the source session/event logging; do not infer a missing feature.")
    else:
        checks.append({"Check": "Required Sessions.exit_feature is populated", "Affected Records": "—",
                       "Result": "Pending verification", "Recommended Action": "Required field is unavailable."})

    if "days_since_registration" in users.columns:
        days_since_registration = pd.to_numeric(users["days_since_registration"], errors="coerce")
        add_check("Non-negative Users.days_since_registration", (days_since_registration < 0).sum(),
                  "Review the derived date boundary for negative values; preserve the source values until corrected from an approved rule.")
    else:
        checks.append({"Check": "Non-negative Users.days_since_registration", "Affected Records": "—",
                       "Result": "Pending verification", "Recommended Action": "Required derived field is unavailable."})

    if {"task_status", "failure_reason"}.issubset(tasks.columns):
        reason_required = tasks["task_status"].isin({"Failed", "Abandoned"})
        add_check("Failed/Abandoned tasks have failure_reason",
                  (reason_required & tasks["failure_reason"].isna()).sum(),
                  "Review failed or abandoned task records without a reason.")
    else:
        checks.append({"Check": "Failed/Abandoned tasks have failure_reason", "Affected Records": "—",
                       "Result": "Pending verification", "Recommended Action": "Task status or failure_reason is unavailable."})

    if {"acquisition_source", "referral_source_detail"}.issubset(users.columns):
        referral_rows = users["acquisition_source"].astype(str).str.strip().str.casefold().eq("referral")
        add_check("Referral users have referral_source_detail",
                  (referral_rows & users["referral_source_detail"].isna()).sum(),
                  "Review referral-acquired user records without source detail.")
    else:
        checks.append({"Check": "Referral users have referral_source_detail", "Affected Records": "—",
                       "Result": "Pending verification", "Recommended Action": "Acquisition source or referral detail is unavailable."})

    # The daily aggregate exposes both task counts, so this comparison is direct.
    if has(daily, "completed_task_count", "task_count"):
        completed = pd.to_numeric(daily["completed_task_count"], errors="coerce")
        total = pd.to_numeric(daily["task_count"], errors="coerce")
        invalid = completed.notna() & total.notna() & (completed > total)
        add_check("Potential task count date-basis mismatch", invalid.sum(),
                  "Review flagged rows. If task_count uses task-view date and completed_task_count uses completion date, this may be expected. Confirm against the source definitions.")
    else:
        checks.append({"Check": "Daily completed_task_count does not exceed task_count", "Affected Records": "—",
                       "Result": "Pending verification", "Recommended Action": "Required daily count columns are unavailable."})

    # Count fields and durations should not be negative; only named count/duration columns are checked.
    for dataset_name, df in datasets.items():
        for column in df.columns:
            if column.endswith("_count") or column in {"session_duration_minutes", "session_duration_seconds"}:
                numeric = pd.to_numeric(df[column], errors="coerce")
                add_check(f"Non-negative {dataset_name}.{column}", (numeric < 0).sum(),
                          "Review negative counts or durations in the source rows.")

    # These earlier audit ideas need a confirmed business rule before a record count is meaningful.
    pending_checks = [
        ("Task viewed versus started timestamp order", "All task rows have task_started_at earlier than task_viewed_at, but the intended field semantics and order are not confirmed."),
        ("Daily task_count versus raw task activity", "The date field used to assign a task to a daily row is not specified."),
        ("Daily activity duration versus raw session duration", "The aggregation, overlap, and unit rules are not specified."),
        ("Daily records matched to session start dates", "Date attribution and timezone rules are not specified."),
        ("Event sequence_number order", "The required ordering/grouping rule for sequence_number is not specified."),
    ]
    for name, reason in pending_checks:
        checks.append({"Check": name, "Affected Records": "—", "Result": "Pending verification",
                       "Recommended Action": reason})

    table(pd.DataFrame(checks))
    note("Affected record counts above are calculated from the currently loaded CSVs. Pending verification means the available columns do not define a safe comparison rule; no count is guessed. Rewards, Wallet, Withdrawals and Referral business metrics remain unavailable from these datasets.")

    if has(daily, "user_id", "activity_date", "task_count", "completed_task_count"):
        daily_completed = pd.to_numeric(daily["completed_task_count"], errors="coerce")
        daily_total = pd.to_numeric(daily["task_count"], errors="coerce")
        mismatch_mask = daily_completed.notna() & daily_total.notna() & (daily_completed > daily_total)
        if mismatch_mask.any():
            mismatch_rows = daily.loc[
                mismatch_mask,
                ["user_id", "activity_date", "task_count", "completed_task_count"],
            ].copy()
            mismatch_rows["Completed Count Above Task Count"] = (
                daily_completed.loc[mismatch_mask] - daily_total.loc[mismatch_mask]
            ).astype(int)
            with st.expander("Inspect daily task-count review records"):
                st.caption(
                    f"{len(mismatch_rows):,} rows have a completed count above the task count. "
                    "The source dictionary does not specify date attribution, so these records are shown for review; no values are changed."
                )
                _stretch(
                    st.download_button,
                    "Download all review records",
                    data=mismatch_rows.to_csv(index=False).encode("utf-8"),
                    file_name="daily_task_count_review_records.csv",
                    mime="text/csv",
                )
                table(mismatch_rows.head(25))
