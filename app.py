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
# ReOrcha UI — frontend-only refresh.
# Backend imports, function signatures, session-state keys and agent workflows
# are intentionally kept compatible with the supplied app.py.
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
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root {
      --ink:#17243b; --muted:#68758a; --line:#e5eaf1; --blue:#3157d5;
      --blue-dark:#2445b5; --canvas:#f6f8fc; --white:#ffffff;
      --green:#16845b; --soft-blue:#edf2ff;
    }
    .stApp { background:var(--canvas); color:var(--ink); }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    h1,h2,h3,h4 { font-family:'Manrope',sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
    .block-container { max-width:1440px; padding:2.1rem 2.6rem 2rem; }
    header[data-testid="stHeader"] { background:transparent; }
    section[data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
    section[data-testid="stSidebar"] > div { padding-top:1.4rem; }
    .brand-row { display:flex; align-items:center; gap:11px; margin-bottom:5px; }
    .brand-mark { width:42px; height:42px; display:flex; align-items:center; justify-content:center;
      border-radius:13px; color:white; font-weight:800; font-size:20px;
      background:linear-gradient(135deg,#3157d5,#718cf0); box-shadow:0 7px 18px #3157d52b; }
    .brand-name { font:800 22px 'Manrope',sans-serif; color:#17243b; letter-spacing:-1px; }
    .brand-sub { color:var(--muted); font-size:11px; margin-top:-3px; }
    .eyebrow { color:var(--blue); font-size:11px; font-weight:800; letter-spacing:1.6px; text-transform:uppercase; }
    .hero { background:linear-gradient(115deg,#172746 0%,#263f79 58%,#3157d5 100%);
      border-radius:22px; padding:30px 34px; color:#fff; margin:4px 0 23px; position:relative; overflow:hidden; }
    .hero:after { content:''; position:absolute; width:260px; height:260px; border:1px solid #ffffff20;
      border-radius:50%; right:-65px; top:-115px; box-shadow:0 0 0 28px #ffffff08,0 0 0 58px #ffffff06; }
    .hero-kicker { color:#c9d5ff; font-size:11px; font-weight:700; letter-spacing:1.7px; text-transform:uppercase; }
    .hero h1 { color:#fff !important; font-size:clamp(27px,3.2vw,42px); line-height:1.13; margin:10px 0 9px; max-width:760px; }
    .hero p { color:#e0e7ff; font-size:15px; line-height:1.65; max-width:720px; margin:0; }
    .hero-status { display:inline-flex; align-items:center; gap:8px; margin-top:19px; padding:7px 11px;
      border:1px solid #ffffff35; border-radius:30px; color:#f1f4ff; font-size:12px; background:#ffffff12; }
    .status-dot { width:7px; height:7px; background:#6ee7b7; border-radius:50%; display:inline-block; }
    .metric-card { background:#fff; border:1px solid var(--line); border-radius:15px; padding:17px 18px; min-height:104px; }
    .metric-label { color:var(--muted); font-size:12px; font-weight:600; }
    .metric-value { color:var(--ink); font:800 27px 'Manrope',sans-serif; margin-top:7px; letter-spacing:-1px; }
    .metric-note { color:#8a95a7; font-size:11px; margin-top:1px; }
    .section-head { margin:24px 0 8px; }
    .section-caption { color:var(--muted); font-size:13px; margin-top:-5px; }
    div[data-baseweb="tab-list"] { gap:7px; padding:6px; background:#edf1f8; border-radius:13px; border:1px solid #e6ebf3; }
    button[data-baseweb="tab"] { border-radius:9px; padding:10px 14px; color:#68758a; font-weight:700; }
    button[data-baseweb="tab"][aria-selected="true"] { background:#fff; color:var(--blue); box-shadow:0 2px 8px #17243b12; }
    div[data-baseweb="tab-highlight"] { display:none; }
    .stButton>button, .stDownloadButton>button { border-radius:10px; min-height:42px; font-weight:700; border:1px solid #d9e0eb; }
    .stButton>button[kind="primary"] { background:var(--blue); border-color:var(--blue); color:#fff; }
    .stButton>button[kind="primary"]:hover { background:var(--blue-dark); border-color:var(--blue-dark); }
    .stDownloadButton>button { background:#fff; color:var(--ink); }
    .stDownloadButton>button:hover { border-color:var(--blue); color:var(--blue); }
    div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
    div[data-testid="stExpander"] { background:#fff; border:1px solid var(--line); border-radius:12px; }
    div[data-testid="stAlert"] { border-radius:11px; }
    .progress-item { display:flex; align-items:center; gap:10px; padding:8px 0; color:#657187; font-size:12px; }
    .progress-icon { width:21px; height:21px; border-radius:50%; border:1px solid #cbd3e0; display:flex;
      align-items:center; justify-content:center; font-size:10px; flex-shrink:0; }
    .progress-done { color:#1d7655; font-weight:700; }
    .progress-done .progress-icon { background:#e8f7f0; border-color:#a9dfc5; color:#16845b; }
    .sidebar-note { background:#f5f7fb; border:1px solid #e7ebf2; padding:12px; border-radius:11px; color:#68758a; font-size:11px; line-height:1.55; }
    .team-card { font-size:12px; line-height:1.9; color:#536177; }
    .team-card strong { color:#17243b; }
    .empty-state { background:#fff; border:1px dashed #cbd5e3; border-radius:15px; padding:30px 22px; text-align:center; }
    .empty-state-title { font:700 16px 'Manrope',sans-serif; color:#26344c; margin-bottom:5px; }
    .empty-state-text { color:#7a879a; font-size:13px; }
    .result-heading { font:800 16px 'Manrope',sans-serif; color:#17243b; margin:18px 0 8px; }
    .footer { border-top:1px solid var(--line); margin-top:35px; padding-top:17px; color:#8a95a7; font-size:11px; }
    @media(max-width:850px) {
      .block-container { padding:1.1rem 1rem 1.5rem; }
      .hero { padding:24px 21px; border-radius:17px; }
      .hero p { font-size:13px; }
      div[data-baseweb="tab-list"] { overflow-x:auto; flex-wrap:nowrap; }
      button[data-baseweb="tab"] { white-space:nowrap; padding:9px 11px; font-size:12px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Keep the existing session-state contract unchanged.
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
# Sidebar: research setup and workflow status
# -----------------------------------------------------------------------------
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown(
            '<div class="brand-row"><div class="brand-mark">R</div><div>'
            '<div class="brand-name">ReOrcha</div><div class="brand-sub">RESEARCH INTELLIGENCE</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown("### Research workspace")
    st.caption("Configure a topic, discover papers, then run the research agents.")

    if not os.environ.get("GEMINI_API_KEY"):
        user_key = st.text_input(
            "Gemini API key",
            type="password",
            help="Alternatively, add GEMINI_API_KEY in your app's deployment secrets.",
        )
        if user_key.strip():
            os.environ["GEMINI_API_KEY"] = user_key.strip()
            st.success("API key added for this session.")
    else:
        st.success("Gemini API key detected")

    topic = st.text_area(
        "Research topic",
        value=st.session_state.topic,
        placeholder="e.g. Explainable AI in healthcare",
        height=105,
        help="Use a focused topic for more relevant literature results.",
    )
    paper_limit = st.slider("Maximum papers to retrieve", 10, 50, 20, step=5)

    if st.button("Discover research papers", type="primary", use_container_width=True):
        if not topic.strip():
            st.warning("Please enter a research topic first.")
        else:
            try:
                with st.spinner("Searching OpenAlex for relevant publications..."):
                    papers = search_research_papers(topic.strip(), paper_limit)
                st.session_state.topic = topic.strip()
                st.session_state.papers = papers or []
                # Reset downstream outputs only after a new search succeeds.
                st.session_state.literature = ""
                st.session_state.evolution = ""
                st.session_state.monitor = None
                st.session_state.gaps = ""
                st.session_state.report = ""
                if papers:
                    st.success(f"Retrieved {len(papers)} papers.")
                else:
                    st.warning("No papers were found. Try a broader topic.")
            except Exception as exc:
                st.error(f"Literature search failed: {exc}")

    st.divider()
    st.markdown("**Workflow progress**")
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
            'Autonomous multi-agent research assistant<br><br>'
            '<strong>Team</strong><br>Muhammad Hammad Hafeez<br>Muhammad Ali Raza<br>Muhammad Aqeel<br><br>'
            '<strong>Supervisor</strong><br>Dr. Javed Rashid<br>Associate Professor, University of Okara</div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="sidebar-note">Your research results remain in the current app session. '
        'Download reports to keep a local copy.</div>',
        unsafe_allow_html=True,
    )


papers = st.session_state.papers
current_topic = st.session_state.topic
api_ready = bool(os.environ.get("GEMINI_API_KEY"))

# -----------------------------------------------------------------------------
# Main header
# -----------------------------------------------------------------------------
if current_topic:
    hero_title = html.escape(current_topic)
    hero_description = "Your research workspace is ready. Explore the literature, track the field's evolution, monitor new publications and assess research opportunities."
else:
    hero_title = "Research, connected.\nInsights, uncovered."
    hero_description = "An intelligent academic research workspace that brings literature discovery, research evolution, publication monitoring and gap assessment into one workflow."

status_label = "Gemini connected" if api_ready else "Gemini API key required for AI analysis"
st.markdown(
    f'<div class="hero"><div class="hero-kicker">REORCHA · RESEARCH INTELLIGENCE WORKSPACE</div>'
    f'<h1>{hero_title}</h1><p>{hero_description}</p>'
    f'<div class="hero-status"><span class="status-dot"></span>{status_label}</div></div>',
    unsafe_allow_html=True,
)

# Summary metrics
if papers:
    valid_years = [p.get("year") for p in papers if p.get("year")]
    total_citations = sum((p.get("citations") or 0) for p in papers)
    abstract_count = sum(bool(p.get("abstract")) for p in papers)
    metrics = [
        (str(len(papers)), "Papers discovered", "In your current research library"),
        (str(len(set(valid_years))), "Publication years", f"{min(valid_years)}–{max(valid_years)}" if valid_years else "Year data unavailable"),
        (f"{total_citations:,}", "Citations", "Combined citation count"),
        (str(abstract_count), "Abstracts available", f"Of {len(papers)} retrieved papers"),
    ]
    metric_cols = st.columns(4)
    for col, (value, label, note) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True,
            )

st.markdown('<div class="section-head"><div class="eyebrow">WORKSPACE</div></div>', unsafe_allow_html=True)
st.markdown('<div class="section-caption">Move through each stage of your research workflow.</div>', unsafe_allow_html=True)

tabs = st.tabs([
    "Literature Library",
    "Evolution Tracker",
    "Research Monitor",
    "Gap Assessment",
    "Final Report",
])

# -----------------------------------------------------------------------------
# 1. Literature Library
# -----------------------------------------------------------------------------
with tabs[0]:
    st.subheader("Literature discovery")
    st.caption("Search and review academic publications retrieved from OpenAlex.")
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
                    with st.spinner("The literature agent is analyzing the retrieved papers..."):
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
            st.markdown('<div class="result-heading">Literature analysis</div>', unsafe_allow_html=True)
            show_result(st.session_state.literature)
    else:
        empty_state("Your literature library is empty", "Enter a research topic in the sidebar and select Discover research papers to get started.")

# -----------------------------------------------------------------------------
# 2. Research Evolution Tracker
# -----------------------------------------------------------------------------
with tabs[1]:
    st.subheader("Research evolution tracker")
    st.caption("Explore publication activity over time and generate an AI-assisted evolution analysis.")
    if papers:
        year_data = pd.DataFrame([{"Year": p.get("year")} for p in papers if p.get("year")])
        if not year_data.empty:
            year_counts = year_data.groupby("Year").size().reset_index(name="Papers")
            fig = px.bar(
                year_counts, x="Year", y="Papers", title="Research publication timeline",
                color_discrete_sequence=["#3157d5"],
            )
            fig.update_layout(
                plot_bgcolor="#ffffff", paper_bgcolor="#ffffff",
                font=dict(color="#26344c", family="DM Sans"),
                margin=dict(l=12, r=12, t=55, b=12),
                xaxis_title="Publication year", yaxis_title="Number of papers",
            )
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Publication year information is not available for the retrieved papers.")
        if st.button("Generate research evolution analysis", type="primary", use_container_width=False):
            try:
                with st.spinner("Tracing how research in this field has evolved..."):
                    st.session_state.evolution = research_evolution_agent(current_topic, papers)
                st.rerun()
            except Exception as exc:
                st.error(f"Evolution analysis failed: {exc}")
        if st.session_state.evolution:
            st.markdown('<div class="result-heading">Evolution analysis</div>', unsafe_allow_html=True)
            show_result(st.session_state.evolution)
    else:
        empty_state("No research timeline yet", "Discover literature first. Publication years will be used to build the timeline.")

# -----------------------------------------------------------------------------
# 3. Research Monitor
# -----------------------------------------------------------------------------
with tabs[2]:
    st.subheader("Research publication monitor")
    st.caption("Check for newer publications related to your current research topic.")
    days = st.selectbox("Look back over", [30, 90, 180, 365], index=2, format_func=lambda value: f"Last {value} days")
    if st.button("Check for new publications", type="primary"):
        if not papers:
            st.warning("Discover literature first so the monitor has a research topic and baseline.")
        else:
            try:
                with st.spinner("Checking for recent publications..."):
                    st.session_state.monitor = research_monitoring_agent(current_topic, papers, days)
                st.rerun()
            except Exception as exc:
                st.error(f"Publication monitoring failed: {exc}")
    if st.session_state.monitor:
        result = st.session_state.monitor
        new_papers = result.get("new_papers", [])
        st.success(f"{len(new_papers)} new publication record(s) found.")
        if result.get("analysis"):
            show_result(result["analysis"])
        if new_papers:
            st.markdown('<div class="result-heading">Newly retrieved publications</div>', unsafe_allow_html=True)
            for paper in new_papers:
                title = paper.get("title", "Untitled paper")
                year = paper.get("year") or "Year unavailable"
                url = paper.get("url")
                line = f"- **{title}** ({year})"
                if url:
                    line += f" — [Open publication]({url})"
                st.markdown(line)
        else:
            st.info("No new publication records were returned for this monitoring period.")
    elif not papers:
        empty_state("Monitoring starts with a topic", "Discover literature first, then choose a monitoring period.")

# -----------------------------------------------------------------------------
# 4. Research Gap Assessment
# -----------------------------------------------------------------------------
with tabs[3]:
    st.subheader("Research gap assessment")
    st.caption("Identify potential underexplored areas from the retrieved literature.")
    st.info("Research gaps are AI-generated analytical suggestions. They should be validated against the original literature before claiming novelty.")
    if st.button("Analyze potential research gaps", type="primary"):
        if not papers:
            st.warning("Discover literature first.")
        else:
            try:
                with st.spinner("Assessing patterns and potential gaps in the literature..."):
                    st.session_state.gaps = research_gap_agent(current_topic, papers)
                st.rerun()
            except Exception as exc:
                st.error(f"Gap assessment failed: {exc}")
    if st.session_state.gaps:
        st.markdown('<div class="result-heading">Research gap analysis</div>', unsafe_allow_html=True)
        show_result(st.session_state.gaps)
    elif not papers:
        empty_state("No literature to assess", "Retrieve research papers to begin identifying potential gaps.")

# -----------------------------------------------------------------------------
# 5. Final Report
# -----------------------------------------------------------------------------
with tabs[4]:
    st.subheader("Research intelligence report")
    st.caption("Combine the available agent outputs into one consolidated research report.")
    if st.button("Generate complete research report", type="primary"):
        if not papers:
            st.warning("Discover research papers first.")
        else:
            try:
                with st.spinner("Compiling the research intelligence report..."):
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
        st.markdown('<div class="result-heading">Export your report</div>', unsafe_allow_html=True)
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
        empty_state("Your final report will appear here", "Discover papers and run the research agents. You can generate a consolidated report at any stage.")
    else:
        st.info("Your paper library is ready. Generate the complete report when you are ready.")

st.markdown(
    '<div class="footer">REORCHA · An agentic AI research assistant · Built for academic research</div>',
    unsafe_allow_html=True,
)
