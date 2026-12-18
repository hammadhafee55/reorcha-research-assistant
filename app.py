import html
import os
import re

import pandas as pd
import plotly.express as px
import streamlit as st

from report_exporter import build_docx_bytes, build_pdf_bytes
from research_backend import (
    literature_discovery_agent,
    research_evolution_agent,
    research_gap_agent,
    research_monitoring_agent,
    research_report_agent,
    search_research_papers,
)

# -----------------------------------------------------------------------------
# ReOrcha UI — Futuristic Editorial Dark-Glass Refresh
# Backend imports, function signatures, session-state keys and agent workflows
# remain compatible with the existing app.
# -----------------------------------------------------------------------------
LOGO_PATH = "assets/reorcha_logo.png"

st.set_page_config(
    page_title="ReOrcha | Research Intelligence",
    page_icon=LOGO_PATH if os.path.exists(LOGO_PATH) else "📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
      --bg-0: #060913;
      --bg-1: #0c1222;
      --surface: rgba(15, 23, 42, 0.72);
      --surface-strong: #10182b;
      --surface-hover: rgba(24, 36, 64, 0.88);
      --line: rgba(148, 163, 184, 0.16);
      --line-glow: rgba(56, 189, 248, 0.42);
      --ink: #f1f5f9;
      --muted: #94a3b8;
      --accent-1: #4f7cff;
      --accent-2: #22d3ee;
      --accent-3: #a855f7;
      --ok: #34d399;
    }

    @keyframes auroraDrift {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }

    @keyframes pulseRing {
      0% { box-shadow: 0 0 0 0 rgba(34, 211, 238, 0.55); }
      70% { box-shadow: 0 0 0 9px rgba(34, 211, 238, 0); }
      100% { box-shadow: 0 0 0 0 rgba(34, 211, 238, 0); }
    }

    @keyframes borderSweep {
      0% { transform: rotate(0deg); }
      100% { transform: rotate(360deg); }
    }

    @keyframes fadeSlideUp {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .stApp {
      background:
        radial-gradient(circle at 12% 10%, rgba(79, 124, 255, 0.16), transparent 36%),
        radial-gradient(circle at 88% 14%, rgba(34, 211, 238, 0.13), transparent 34%),
        radial-gradient(circle at 50% 95%, rgba(168, 85, 247, 0.12), transparent 42%),
        var(--bg-0);
      color: var(--ink);
    }

    html, body, [class*="css"] {
      font-family: 'Plus Jakarta Sans', sans-serif;
      color: var(--ink);
    }

    h1, h2, h3, h4 {
      font-family: 'Space Grotesk', sans-serif !important;
      color: var(--ink) !important;
      letter-spacing: -0.025em;
    }

    .block-container {
      max-width: 1440px;
      padding: 1.9rem 2.5rem 2.4rem;
      animation: fadeSlideUp 0.45s ease-out;
    }

    header[data-testid="stHeader"] {
      background: transparent;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
      background: linear-gradient(180deg, #0b1020 0%, #070b14 100%);
      border-right: 1px solid var(--line);
    }

    section[data-testid="stSidebar"] > div {
      padding-top: 1.35rem;
    }

    .brand-row {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 10px;
    }

    .brand-mark {
      width: 44px;
      height: 44px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font: 700 21px 'Space Grotesk', sans-serif;
      color: #ffffff;
      background: linear-gradient(135deg, var(--accent-1), var(--accent-2));
      box-shadow: 0 0 24px rgba(34, 211, 238, 0.28);
    }

    .brand-name {
      font: 700 22px 'Space Grotesk', sans-serif;
      color: #ffffff;
      letter-spacing: -0.03em;
    }

    .brand-sub {
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 1.8px;
      color: var(--accent-2);
      text-transform: uppercase;
      margin-top: -2px;
    }

    /* Hero Banner */
    .hero {
      position: relative;
      overflow: hidden;
      border-radius: 24px;
      padding: 34px 38px;
      margin: 4px 0 24px;
      border: 1px solid rgba(125, 211, 252, 0.24);
      background: linear-gradient(125deg, #0f1b38 0%, #16224a 45%, #1d1b4b 78%, #0e2942 100%);
      background-size: 200% 200%;
      animation: auroraDrift 14s ease infinite;
      box-shadow: 0 24px 60px rgba(2, 6, 23, 0.65);
    }

    .hero::before {
      content: "";
      position: absolute;
      inset: -60%;
      background: conic-gradient(from 90deg, transparent, rgba(34, 211, 238, 0.14), rgba(168, 85, 247, 0.14), transparent);
      animation: borderSweep 18s linear infinite;
      pointer-events: none;
    }

    .hero > * {
      position: relative;
      z-index: 1;
    }

    .hero-kicker {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 2px;
      text-transform: uppercase;
      color: #67e8f9;
      background: rgba(15, 23, 42, 0.55);
      border: 1px solid rgba(103, 232, 249, 0.28);
      padding: 6px 12px;
      border-radius: 999px;
    }

    .hero h1 {
      font-size: clamp(28px, 3.4vw, 44px) !important;
      line-height: 1.12 !important;
      margin: 14px 0 10px !important;
      max-width: 780px;
      background: linear-gradient(95deg, #ffffff 0%, #dbeafe 52%, #a5f3fc 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .hero p {
      color: #cbd5e1;
      font-size: 15px;
      line-height: 1.68;
      max-width: 730px;
      margin: 0;
    }

    .hero-status {
      display: inline-flex;
      align-items: center;
      gap: 9px;
      margin-top: 20px;
      padding: 8px 14px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      color: #e2e8f0;
      background: rgba(6, 11, 24, 0.65);
      border: 1px solid rgba(148, 163, 184, 0.28);
      backdrop-filter: blur(10px);
    }

    .status-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent-2);
      animation: pulseRing 2.2s infinite;
    }

    /* Metric Cards */
    .metric-card {
      background: var(--surface);
      backdrop-filter: blur(14px);
      border: 1px solid var(--line);
      border-radius: 18px;
      padding: 19px 21px;
      min-height: 112px;
      transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    }

    .metric-card:hover {
      transform: translateY(-3px);
      border-color: var(--line-glow);
      box-shadow: 0 14px 30px rgba(2, 6, 23, 0.55);
    }

    .metric-label {
      color: var(--muted);
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.8px;
    }

    .metric-value {
      font: 700 30px 'Space Grotesk', sans-serif;
      margin-top: 8px;
      background: linear-gradient(90deg, #ffffff, #7dd3fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .metric-note {
      color: #64748b;
      font-size: 11.5px;
      margin-top: 3px;
    }

    /* Section Header */
    .eyebrow {
      color: var(--accent-2);
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 2px;
      text-transform: uppercase;
    }

    .section-head {
      margin: 26px 0 6px;
    }

    .section-caption {
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 10px;
    }

    /* Tabs */
    div[data-baseweb="tab-list"] {
      gap: 8px;
      padding: 7px;
      border-radius: 16px;
      background: rgba(12, 18, 34, 0.88);
      border: 1px solid var(--line);
    }

    button[data-baseweb="tab"] {
      border-radius: 11px !important;
      padding: 10px 16px !important;
      color: var(--muted) !important;
      font-weight: 700 !important;
      transition: all 0.2s ease !important;
    }

    button[data-baseweb="tab"]:hover {
      color: #ffffff !important;
      background: rgba(79, 124, 255, 0.14) !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
      color: #ffffff !important;
      background: linear-gradient(135deg, var(--accent-1), #3b82f6) !important;
      box-shadow: 0 6px 20px rgba(79, 124, 255, 0.38) !important;
    }

    div[data-baseweb="tab-highlight"] {
      display: none;
    }

    /* Inputs & Buttons */
    .stTextInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
      background-color: #0e1629 !important;
      color: #f8fafc !important;
      border: 1px solid var(--line) !important;
      border-radius: 12px !important;
    }

    .stTextInput input:focus, .stTextArea textarea:focus {
      border-color: var(--accent-2) !important;
      box-shadow: 0 0 0 2px rgba(34, 211, 238, 0.18) !important;
    }

    .stButton > button, .stDownloadButton > button {
      border-radius: 12px;
      min-height: 44px;
      font-weight: 700;
      border: 1px solid var(--line);
      background: var(--surface-strong);
      color: var(--ink);
      transition: all 0.22s ease;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
      transform: translateY(-1px);
      border-color: var(--accent-2);
      color: #ffffff;
      box-shadow: 0 8px 22px rgba(34, 211, 238, 0.16);
    }

    .stButton > button[kind="primary"] {
      background: linear-gradient(135deg, var(--accent-1), #06b6d4);
      border: none;
      color: #ffffff;
      box-shadow: 0 10px 24px rgba(79, 124, 255, 0.32);
    }

    .stButton > button[kind="primary"]:hover {
      filter: brightness(1.08);
      box-shadow: 0 12px 28px rgba(34, 211, 238, 0.36);
    }

    div[data-testid="stDataFrame"], div[data-testid="stExpander"] {
      border: 1px solid var(--line);
      border-radius: 16px;
      background: var(--surface);
    }

    /* Progress Pipeline */
    .progress-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 10px;
      margin-bottom: 4px;
      border-radius: 10px;
      color: var(--muted);
      font-size: 12.5px;
      border: 1px solid transparent;
    }

    .progress-icon {
      width: 22px;
      height: 22px;
      border-radius: 50%;
      border: 1px solid rgba(148, 163, 184, 0.35);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 11px;
      flex-shrink: 0;
    }

    .progress-done {
      color: #ecfdf5;
      font-weight: 700;
      background: rgba(16, 185, 129, 0.1);
      border-color: rgba(52, 211, 153, 0.28);
    }

    .progress-done .progress-icon {
      background: rgba(16, 185, 129, 0.22);
      border-color: var(--ok);
      color: var(--ok);
    }

    .sidebar-note {
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid var(--line);
      padding: 12px 14px;
      border-radius: 13px;
      color: var(--muted);
      font-size: 11.5px;
      line-height: 1.6;
      margin-top: 10px;
    }

    .team-card {
      font-size: 12.5px;
      line-height: 1.85;
      color: #cbd5e1;
    }

    .team-card strong {
      color: #67e8f9;
    }

    .empty-state {
      background: rgba(12, 18, 34, 0.65);
      border: 1px dashed rgba(125, 211, 252, 0.3);
      border-radius: 18px;
      padding: 36px 24px;
      text-align: center;
      animation: fadeSlideUp 0.35s ease-out;
    }

    .empty-state-title {
      font: 700 17px 'Space Grotesk', sans-serif;
      color: #f8fafc;
      margin-bottom: 6px;
    }

    .empty-state-text {
      color: var(--muted);
      font-size: 13.5px;
    }

    .result-heading {
      font: 700 16px 'Space Grotesk', sans-serif;
      color: #e2e8f0;
      margin: 20px 0 8px;
      padding-left: 10px;
      border-left: 3px solid var(--accent-2);
    }

    .footer {
      border-top: 1px solid var(--line);
      margin-top: 40px;
      padding-top: 18px;
      color: var(--muted);
      font-size: 12px;
      text-align: center;
    }

    @media (max-width: 850px) {
      .block-container { padding: 1.1rem 1rem 1.6rem; }
      .hero { padding: 24px 20px; border-radius: 18px; }
      div[data-baseweb="tab-list"] { overflow-x: auto; flex-wrap: nowrap; }
      button[data-baseweb="tab"] { white-space: nowrap; font-size: 12px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Keep existing session-state contract unchanged.
defaults = {
    "papers": [],
    "topic": "",
    "literature": "",
    "evolution": "",
    "monitor": None,
    "gaps": "",
    "report": "",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def show_result(content):
    with st.container(border=True):
        st.markdown(content)


def safe_filename(topic):
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", topic or "ReOrcha_Research_Report")
    return slug.strip("_") or "ReOrcha_Research_Report"


def empty_state(title, message):
    st.markdown(
        f'<div class="empty-state"><div class="empty-state-title">{html.escape(title)}</div>'
        f'<div class="empty-state-text">{html.escape(message)}</div></div>',
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# Sidebar
# -----------------------------------------------------------------------------
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown(
            '<div class="brand-row"><div class="brand-mark">R</div><div>'
            '<div class="brand-name">ReOrcha</div><div class="brand-sub">Neural Research OS</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### Control deck")
    st.caption("Define a research domain, index papers, and run autonomous agents.")

    if not os.environ.get("GEMINI_API_KEY") and "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = str(st.secrets["GEMINI_API_KEY"]).strip()

    if not os.environ.get("GEMINI_API_KEY"):
        user_key = st.text_input(
            "Workspace API key",
            type="password",
            help="Optional session key if not already configured in deployment secrets.",
        )
        if user_key.strip():
            os.environ["GEMINI_API_KEY"] = user_key.strip()
            st.success("Session key active.")
    else:
        st.success("Workspace key configured")

    topic = st.text_area(
        "Research topic",
        value=st.session_state.topic,
        placeholder="e.g. Explainable AI in healthcare",
        height=102,
    )
    paper_limit = st.slider("Paper retrieval cap", 10, 50, 20, step=5)

    if st.button("Discover research papers", type="primary", use_container_width=True):
        if not topic.strip():
            st.warning("Please enter a research topic first.")
        else:
            try:
                with st.spinner("Indexing publications from OpenAlex..."):
                    papers = search_research_papers(topic.strip(), paper_limit)
                st.session_state.topic = topic.strip()
                st.session_state.papers = papers or []
                st.session_state.literature = ""
                st.session_state.evolution = ""
                st.session_state.monitor = None
                st.session_state.gaps = ""
                st.session_state.report = ""
                if papers:
                    st.success(f"Indexed {len(papers)} publications.")
                else:
                    st.warning("No matching papers found.")
            except Exception as exc:
                st.error(f"Literature search failed: {exc}")

    st.divider()
    st.markdown("**Pipeline telemetry**")
    progress_steps = [
        ("Literature discovery", bool(st.session_state.papers)),
        ("Literature analysis", bool(st.session_state.literature)),
        ("Research evolution", bool(st.session_state.evolution)),
        ("Publication monitoring", bool(st.session_state.monitor)),
        ("Research gap assessment", bool(st.session_state.gaps)),
        ("Final report", bool(st.session_state.report)),
    ]
    for label, complete in progress_steps:
        css_class = "progress-item progress-done" if complete else "progress-item"
        symbol = "✓" if complete else "·"
        st.markdown(
            f'<div class="{css_class}"><span class="progress-icon">{symbol}</span>{html.escape(label)}</div>',
            unsafe_allow_html=True,
        )

    st.divider()
    with st.expander("Project & team"):
        st.markdown(
            '<div class="team-card"><strong>ReOrcha</strong><br>'
            'Autonomous multi-agent research workspace<br><br>'
            '<strong>Team</strong><br>Muhammad Hammad Hafeez<br>Muhammad Ali Raza<br>Muhammad Aqeel<br><br>'
            '<strong>Supervisor</strong><br>Dr. Javed Rashid<br>Associate Professor, University of Okara</div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="sidebar-note">Session outputs stay active while connected. Export reports for permanent archives.</div>',
        unsafe_allow_html=True,
    )

papers = st.session_state.papers
current_topic = st.session_state.topic
api_ready = bool(os.environ.get("GEMINI_API_KEY"))

# -----------------------------------------------------------------------------
# Hero Header (No provider/model branding)
# -----------------------------------------------------------------------------
if current_topic:
    hero_title = html.escape(current_topic)
    hero_description = "Active research workspace initialized. Synthesize literature, trace timelines, monitor recent releases, and map frontier gaps."
else:
    hero_title = "Research, synthesized.\nFrontiers, mapped."
    hero_description = "A futuristic multi-agent research workspace unifying discovery, temporal evolution, publication monitoring, and gap intelligence."

status_label = "Agent Engine Ready" if api_ready else "Workspace Key Required"
st.markdown(
    f'<div class="hero"><div class="hero-kicker">✦ REORCHA · AUTONOMOUS RESEARCH OS</div>'
    f'<h1>{hero_title}</h1><p>{hero_description}</p>'
    f'<div class="hero-status"><span class="status-dot"></span>{status_label}</div></div>',
    unsafe_allow_html=True,
)

# Metrics
if papers:
    valid_years = [p.get("year") for p in papers if p.get("year")]
    total_citations = sum((p.get("citations") or 0) for p in papers)
    abstract_count = sum(bool(p.get("abstract")) for p in papers)
    metrics = [
        (str(len(papers)), "Indexed Papers", "Active corpus size"),
        (str(len(set(valid_years))), "Year Span", f"{min(valid_years)}–{max(valid_years)}" if valid_years else "Unavailable"),
        (f"{total_citations:,}", "Citations", "Aggregate impact"),
        (str(abstract_count), "Abstracts", f"Out of {len(papers)} records"),
    ]
    metric_cols = st.columns(4)
    for col, (value, label, note) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True,
            )

st.markdown('<div class="section-head"><div class="eyebrow">INTELLIGENCE MODULES</div></div>', unsafe_allow_html=True)
st.markdown('<div class="section-caption">Switch across stages to inspect records, synthesize trends, and export reports.</div>', unsafe_allow_html=True)

tabs = st.tabs([
    "Literature Library",
    "Evolution Tracker",
    "Research Monitor",
    "Gap Assessment",
    "Final Report",
])

# 1. Literature Library
with tabs[0]:
    st.subheader("Literature discovery")
    st.caption("Curated publication records retrieved from OpenAlex.")
    if papers:
        df = pd.DataFrame([
            {
                "Title": p.get("title", ""),
                "Year": p.get("year", ""),
                "Authors": p.get("authors", ""),
                "Citations": p.get("citations", 0),
                "Venue": p.get("venue", ""),
            }
            for p in papers
        ])
        st.dataframe(df, use_container_width=True, hide_index=True)
        col_download, col_agent = st.columns([1, 1])
        with col_download:
            st.download_button(
                "Download paper library (CSV)",
                df.to_csv(index=False).encode("utf-8-sig"),
                "reorcha_paper_library.csv",
                "text/csv",
                use_container_width=True,
            )
        with col_agent:
            if st.button("Run literature analysis agent", type="primary", use_container_width=True, key="literature_button"):
                try:
                    with st.spinner("Synthesizing themes and methodologies..."):
                        st.session_state.literature = literature_discovery_agent(current_topic, papers)
                    st.rerun()
                except Exception as exc:
                    st.error(f"Literature analysis failed: {exc}")

        with st.expander("Read paper abstracts and open publications"):
            for index, paper in enumerate(papers, start=1):
                st.markdown(f"**{index}. {paper.get('title', 'Untitled paper')}**")
                st.caption(f"{paper.get('authors', 'Authors unavailable')} · {paper.get('year') or 'Year unavailable'}")
                st.write(paper.get("abstract") or "Abstract unavailable.")
                if paper.get("url"):
                    st.markdown(f"[Open publication]({paper['url']})")
                if index != len(papers):
                    st.divider()
        if st.session_state.literature:
            st.markdown('<div class="result-heading">Literature synthesis</div>', unsafe_allow_html=True)
            show_result(st.session_state.literature)
    else:
        empty_state("Corpus is empty", "Enter a research topic in the sidebar and click Discover research papers.")

# 2. Evolution Tracker
with tabs[1]:
    st.subheader("Research evolution tracker")
    st.caption("Chronological output density and longitudinal trajectory analysis.")
    if papers:
        year_data = pd.DataFrame([{"Year": p.get("year")} for p in papers if p.get("year")])
        if not year_data.empty:
            year_counts = year_data.groupby("Year").size().reset_index(name="Papers")
            fig = px.bar(
                year_counts, x="Year", y="Papers", title="Publication Velocity Timeline",
                color_discrete_sequence=["#22d3ee"],
            )
            fig.update_layout(
                plot_bgcolor="#0c1222",
                paper_bgcolor="#0c1222",
                font=dict(color="#e2e8f0", family="Plus Jakarta Sans"),
                margin=dict(l=14, r=14, t=54, b=14),
                xaxis=dict(gridcolor="rgba(148,163,184,0.12)"),
                yaxis=dict(gridcolor="rgba(148,163,184,0.12)"),
                xaxis_title="Publication year",
                yaxis_title="Papers",
            )
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Publication year metadata is unavailable for these records.")

        if st.button("Generate research evolution analysis", type="primary"):
            try:
                with st.spinner("Tracing historical milestones and shifts..."):
                    st.session_state.evolution = research_evolution_agent(current_topic, papers)
                st.rerun()
            except Exception as exc:
                st.error(f"Evolution analysis failed: {exc}")

        if st.session_state.evolution:
            st.markdown('<div class="result-heading">Evolution trajectory</div>', unsafe_allow_html=True)
            show_result(st.session_state.evolution)
    else:
        empty_state("No timeline generated", "Discover literature first to visualize publication velocity.")

# 3. Research Monitor
with tabs[2]:
    st.subheader("Research publication monitor")
    st.caption("Detect recent publications beyond your baseline corpus.")
    days = st.selectbox("Monitoring window", [30, 90, 180, 365], index=2, format_func=lambda v: f"Last {v} days")
    if st.button("Check for new publications", type="primary"):
        if not papers:
            st.warning("Discover literature first to establish a baseline.")
        else:
            try:
                with st.spinner("Scanning recent releases..."):
                    st.session_state.monitor = research_monitoring_agent(current_topic, papers, days)
                st.rerun()
            except Exception as exc:
                st.error(f"Publication monitoring failed: {exc}")

    if st.session_state.monitor:
        result = st.session_state.monitor
        new_papers = result.get("new_papers", [])
        st.success(f"{len(new_papers)} new publication record(s) detected.")
        if result.get("analysis"):
            show_result(result["analysis"])
        if new_papers:
            st.markdown('<div class="result-heading">Recent publications</div>', unsafe_allow_html=True)
            for paper in new_papers:
                title = paper.get("title", "Untitled paper")
                year = paper.get("year") or "Year unavailable"
                url = paper.get("url")
                line = f"- **{title}** ({year})" + (f" — [Open publication]({url})" if url else "")
                st.markdown(line)
    elif not papers:
        empty_state("Monitor standing by", "Retrieve a baseline corpus first, then choose a lookback window.")

# 4. Gap Assessment
with tabs[3]:
    st.subheader("Research gap assessment")
    st.caption("Surface methodological constraints, dataset blind spots, and open questions.")
    st.info("Suggested gaps are analytical hypotheses and should be verified against primary literature.")
    if st.button("Analyze potential research gaps", type="primary"):
        if not papers:
            st.warning("Discover literature first.")
        else:
            try:
                with st.spinner("Evaluating limitations and open frontiers..."):
                    st.session_state.gaps = research_gap_agent(current_topic, papers)
                st.rerun()
            except Exception as exc:
                st.error(f"Gap assessment failed: {exc}")

    if st.session_state.gaps:
        st.markdown('<div class="result-heading">Gap intelligence</div>', unsafe_allow_html=True)
        show_result(st.session_state.gaps)
    elif not papers:
        empty_state("No corpus to assess", "Retrieve publications to initiate gap analysis.")

# 5. Final Report
with tabs[4]:
    st.subheader("Research intelligence report")
    st.caption("Compile all completed agent outputs into a structured academic brief.")
    if st.button("Generate complete research report", type="primary"):
        if not papers:
            st.warning("Discover research papers first.")
        else:
            try:
                with st.spinner("Compiling consolidated intelligence report..."):
                    st.session_state.report = research_report_agent(
                        current_topic,
                        papers,
                        st.session_state.literature or "Not generated.",
                        st.session_state.evolution or "Not generated.",
                        (st.session_state.monitor or {}).get("analysis", "Not generated."),
                        st.session_state.gaps or "Not generated.",
                    )
                st.rerun()
            except Exception as exc:
                st.error(f"Report generation failed: {exc}")

    if st.session_state.report:
        filename = safe_filename(current_topic)
        st.markdown('<div class="result-heading">Export suite</div>', unsafe_allow_html=True)
        export_cols = st.columns(4)
        with export_cols[0]:
            docx_bytes = build_docx_bytes(current_topic, st.session_state.report)
            st.download_button(
                "Word document", docx_bytes, f"{filename}.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
        with export_cols[1]:
            pdf_bytes = build_pdf_bytes(current_topic, st.session_state.report)
            st.download_button("PDF report", pdf_bytes, f"{filename}.pdf", "application/pdf", use_container_width=True)
        with export_cols[2]:
            st.download_button(
                "Markdown file", st.session_state.report.encode("utf-8"), f"{filename}.md",
                "text/markdown", use_container_width=True,
            )
        with export_cols[3]:
            csv_df = pd.DataFrame([
                {
                    "Title": p.get("title", ""),
                    "Year": p.get("year", ""),
                    "Authors": p.get("authors", ""),
                    "Citations": p.get("citations", 0),
                    "URL": p.get("url", ""),
                }
                for p in papers
            ])
            st.download_button(
                "Paper library CSV", csv_df.to_csv(index=False).encode("utf-8-sig"),
                f"{filename}_papers.csv", "text/csv", use_container_width=True,
            )
        st.markdown('<div class="result-heading">Report preview</div>', unsafe_allow_html=True)
        show_result(st.session_state.report)
    elif not papers:
        empty_state("Report canvas ready", "Discover papers and run modules to compile your final brief.")
    else:
        st.info("Corpus ready. Generate the complete report whenever you are set.")

st.markdown(
    '<div class="footer">REORCHA · Autonomous Research Intelligence Workspace</div>',
    unsafe_allow_html=True,
)
