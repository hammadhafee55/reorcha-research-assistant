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
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap');

    :root {
      --bg: #f2f5fb;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #52607a;
      --line: #dbe3f0;
      --cobalt: #2563eb;
      --indigo: #4f46e5;
      --cyan: #06b6d4;
      --violet: #7c3aed;
      --mint: #059669;
    }

    @keyframes meshShift {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }

    @keyframes floatGlow {
      0%, 100% { transform: translateY(0px) scale(1); }
      50% { transform: translateY(-6px) scale(1.03); }
    }

    @keyframes pulseDot {
      0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.75); }
      70% { box-shadow: 0 0 0 10px rgba(52, 211, 153, 0); }
      100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
    }

    @keyframes riseIn {
      from { opacity: 0; transform: translateY(8px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .stApp {
      background:
        radial-gradient(900px 420px at 8% -4%, rgba(37, 99, 235, 0.14), transparent 60%),
        radial-gradient(760px 380px at 95% 4%, rgba(6, 182, 212, 0.14), transparent 58%),
        radial-gradient(700px 420px at 55% 100%, rgba(124, 58, 237, 0.10), transparent 60%),
        var(--bg);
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
      padding: 1.6rem 2.4rem 2.4rem;
      animation: riseIn 0.35s ease-out;
    }

    header[data-testid="stHeader"] { background: transparent; }

    /* Sidebar: crisp luminous white rail */
    section[data-testid="stSidebar"] {
      background: linear-gradient(180deg, #ffffff 0%, #f8faff 100%) !important;
      border-right: 1px solid var(--line) !important;
    }
    section[data-testid="stSidebar"] * {
      color: var(--ink);
    }
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {
      color: var(--muted) !important;
    }

    .brand-row {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;
    }
    .brand-mark {
      width: 46px;
      height: 46px;
      border-radius: 15px;
      display: flex;
      align-items: center;
      justify-content: center;
      font: 700 22px 'Space Grotesk', sans-serif;
      color: #ffffff !important;
      background: linear-gradient(135deg, var(--cobalt), var(--cyan));
      box-shadow: 0 10px 24px rgba(37, 99, 235, 0.28);
    }
    .brand-name {
      font: 700 22px 'Space Grotesk', sans-serif;
      color: var(--ink) !important;
      line-height: 1.05;
    }
    .brand-sub {
      font-size: 10px;
      font-weight: 800;
      letter-spacing: 1.7px;
      text-transform: uppercase;
      background: linear-gradient(90deg, var(--cobalt), var(--violet));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    /* Fix Streamlit alerts so they never render as harsh white slabs */
    div[data-testid="stAlert"] {
      border-radius: 13px !important;
      border: 1px solid rgba(37, 99, 235, 0.22) !important;
      background: linear-gradient(135deg, rgba(239, 246, 255, 0.95), rgba(236, 254, 255, 0.95)) !important;
      color: #0f172a !important;
      box-shadow: 0 6px 18px rgba(37, 99, 235, 0.06);
    }
    div[data-testid="stAlert"] * {
      color: #0f172a !important;
    }

    /* Inputs */
    .stTextInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
      background: #ffffff !important;
      color: #0f172a !important;
      border: 1.5px solid #cbd5e1 !important;
      border-radius: 12px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
      border-color: var(--cobalt) !important;
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14) !important;
    }

    /* Hero Banner: vivid electric prism with animated orbs */
    .hero {
      position: relative;
      overflow: hidden;
      border-radius: 26px;
      padding: 36px 40px;
      margin: 2px 0 24px;
      color: #ffffff;
      background: linear-gradient(120deg, #0f172a 0%, #1d4ed8 46%, #0891b2 78%, #6d28d9 100%);
      background-size: 220% 220%;
      animation: meshShift 12s ease infinite;
      box-shadow: 0 22px 50px rgba(29, 78, 216, 0.25);
      border: 1px solid rgba(255, 255, 255, 0.24);
    }
    .hero::before {
      content: "";
      position: absolute;
      width: 340px;
      height: 340px;
      right: -80px;
      top: -120px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(34, 211, 238, 0.45), transparent 70%);
      animation: floatGlow 6s ease-in-out infinite;
      pointer-events: none;
    }
    .hero::after {
      content: "";
      position: absolute;
      width: 240px;
      height: 240px;
      left: 35%;
      bottom: -120px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(167, 139, 250, 0.42), transparent 70%);
      animation: floatGlow 8s ease-in-out infinite reverse;
      pointer-events: none;
    }
    .hero > * { position: relative; z-index: 1; }

    .hero-kicker {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 13px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 1.8px;
      text-transform: uppercase;
      color: #e0f2fe;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.28);
      backdrop-filter: blur(8px);
    }
    .hero h1 {
      color: #ffffff !important;
      font-size: clamp(30px, 3.6vw, 46px) !important;
      line-height: 1.08 !important;
      margin: 14px 0 10px !important;
      max-width: 780px;
      text-shadow: 0 4px 24px rgba(0, 0, 0, 0.18);
    }
    .hero p {
      color: rgba(241, 245, 249, 0.94);
      font-size: 15.5px;
      line-height: 1.65;
      max-width: 720px;
      margin: 0;
    }
    .hero-status {
      display: inline-flex;
      align-items: center;
      gap: 9px;
      margin-top: 20px;
      padding: 8px 15px;
      border-radius: 999px;
      font-size: 12.5px;
      font-weight: 700;
      color: #ffffff;
      background: rgba(15, 23, 42, 0.42);
      border: 1px solid rgba(255, 255, 255, 0.3);
      backdrop-filter: blur(10px);
    }
    .status-dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: #34d399;
      animation: pulseDot 2s infinite;
    }

    /* Metrics */
    .metric-card {
      position: relative;
      overflow: hidden;
      background: rgba(255, 255, 255, 0.92);
      backdrop-filter: blur(12px);
      border: 1px solid var(--line);
      border-radius: 18px;
      padding: 19px 21px;
      min-height: 112px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
      transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    }
    .metric-card::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3.5px;
      background: linear-gradient(90deg, var(--cobalt), var(--cyan), var(--violet));
    }
    .metric-card:hover {
      transform: translateY(-4px);
      border-color: rgba(37, 99, 235, 0.45);
      box-shadow: 0 16px 34px rgba(37, 99, 235, 0.14);
    }
    .metric-label {
      font-size: 11.5px;
      font-weight: 800;
      letter-spacing: 0.9px;
      text-transform: uppercase;
      color: var(--muted);
    }
    .metric-value {
      font: 700 31px 'Space Grotesk', sans-serif;
      margin-top: 6px;
      background: linear-gradient(90deg, #0f172a, var(--cobalt));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .metric-note { font-size: 12px; color: #64748b; margin-top: 2px; }

    /* Section & Tabs */
    .eyebrow {
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 2px;
      text-transform: uppercase;
      background: linear-gradient(90deg, var(--cobalt), var(--violet));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .section-head { margin: 24px 0 4px; }
    .section-caption { color: var(--muted); font-size: 13.5px; margin-bottom: 12px; }

    div[data-baseweb="tab-list"] {
      gap: 8px;
      padding: 7px;
      border-radius: 16px;
      background: rgba(255, 255, 255, 0.85);
      border: 1px solid var(--line);
      box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
    }
    button[data-baseweb="tab"] {
      border-radius: 11px !important;
      padding: 10px 16px !important;
      color: #475569 !important;
      font-weight: 700 !important;
      transition: all 0.2s ease !important;
    }
    button[data-baseweb="tab"]:hover {
      color: var(--cobalt) !important;
      background: rgba(37, 99, 235, 0.08) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
      color: #ffffff !important;
      background: linear-gradient(135deg, var(--cobalt), var(--indigo)) !important;
      box-shadow: 0 8px 20px rgba(37, 99, 235, 0.32) !important;
    }
    div[data-baseweb="tab-highlight"] { display: none; }

    /* Buttons */
    .stButton > button, .stDownloadButton > button {
      border-radius: 12px;
      min-height: 44px;
      font-weight: 700;
      border: 1.5px solid #cbd5e1;
      background: #ffffff;
      color: #0f172a;
      transition: all 0.2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
      transform: translateY(-2px);
      border-color: var(--cobalt);
      color: var(--cobalt);
      box-shadow: 0 10px 22px rgba(37, 99, 235, 0.14);
    }
    .stButton > button[kind="primary"] {
      background: linear-gradient(135deg, var(--cobalt), var(--cyan)) !important;
      border: none !important;
      color: #ffffff !important;
      box-shadow: 0 10px 24px rgba(37, 99, 235, 0.30);
    }
    .stButton > button[kind="primary"]:hover {
      filter: brightness(1.06);
      box-shadow: 0 14px 30px rgba(6, 182, 212, 0.34);
    }

    /* Pipeline items */
    .progress-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 10px;
      margin-bottom: 5px;
      border-radius: 11px;
      font-size: 12.5px;
      color: #475569;
      background: #f1f5f9;
      border: 1px solid #e2e8f0;
    }
    .progress-icon {
      width: 22px; height: 22px; border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 11px; font-weight: 800; background: #ffffff; border: 1px solid #cbd5e1;
    }
    .progress-done {
      color: #065f46; font-weight: 700;
      background: linear-gradient(135deg, #ecfdf5, #d1fae5);
      border-color: #6ee7b7;
    }
    .progress-done .progress-icon {
      background: #10b981; color: #ffffff; border-color: #10b981;
    }

    .empty-state {
      background: linear-gradient(135deg, rgba(255,255,255,0.92), rgba(239,246,255,0.92));
      border: 1.5px dashed #93c5fd;
      border-radius: 20px;
      padding: 38px 24px;
      text-align: center;
    }
    .empty-state-title { font: 700 18px 'Space Grotesk', sans-serif; color: var(--ink); margin-bottom: 6px; }
    .empty-state-text { color: var(--muted); font-size: 13.5px; }

    .result-heading {
      font: 700 16px 'Space Grotesk', sans-serif;
      color: var(--ink);
      margin: 20px 0 8px;
      padding-left: 12px;
      border-left: 4px solid var(--cobalt);
    }

    .sidebar-note {
      background: #eff6ff;
      border: 1px solid #bfdbfe;
      padding: 12px 14px;
      border-radius: 13px;
      color: #1e3a8a;
      font-size: 11.5px;
      line-height: 1.55;
      margin-top: 10px;
    }
    .team-card { font-size: 12.5px; line-height: 1.85; color: #334155; }
    .team-card strong { color: var(--cobalt); }
    .footer {
      border-top: 1px solid var(--line);
      margin-top: 40px; padding-top: 18px;
      color: var(--muted); font-size: 12px; text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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


with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown(
            '<div class="brand-row"><div class="brand-mark">R</div><div>'
            '<div class="brand-name">ReOrcha</div><div class="brand-sub">Research Intelligence</div>'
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

if current_topic:
    hero_title = html.escape(current_topic)
    hero_description = "Active research workspace initialized. Synthesize literature, trace timelines, monitor recent releases, and map frontier gaps."
else:
    hero_title = "Research, synthesized.\nFrontiers, mapped."
    hero_description = "A multi-agent research workspace unifying discovery, temporal evolution, publication monitoring, and gap intelligence."

status_label = "Agent Engine Ready" if api_ready else "Workspace Key Required"
st.markdown(
    f'<div class="hero"><div class="hero-kicker">✦ REORCHA · RESEARCH INTELLIGENCE</div>'
    f'<h1>{hero_title}</h1><p>{hero_description}</p>'
    f'<div class="hero-status"><span class="status-dot"></span>{status_label}</div></div>',
    unsafe_allow_html=True,
)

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

with tabs[1]:
    st.subheader("Research evolution tracker")
    st.caption("Chronological output density and longitudinal trajectory analysis.")
    if papers:
        year_data = pd.DataFrame([{"Year": p.get("year")} for p in papers if p.get("year")])
        if not year_data.empty:
            year_counts = year_data.groupby("Year").size().reset_index(name="Papers")
            fig = px.bar(
                year_counts, x="Year", y="Papers", title="Publication Velocity Timeline",
                color_discrete_sequence=["#2563eb"],
            )
            fig.update_layout(
                plot_bgcolor="#ffffff",
                paper_bgcolor="#ffffff",
                font=dict(color="#0f172a", family="Plus Jakarta Sans"),
                margin=dict(l=14, r=14, t=54, b=14),
                xaxis=dict(gridcolor="#e2e8f0"),
                yaxis=dict(gridcolor="#e2e8f0"),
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
