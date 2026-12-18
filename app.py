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
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600;6..72,700&display=swap');

    :root {
      --navy: #0f1f38;
      --navy-input: #1c3152;
      --navy-line: #2e466b;
      --canvas: #f8fafc;
      --paper: #ffffff;
      --ink: #0f1f38;
      --muted: #64748b;
      --line: #e2e8f0;
      --amber: #f2b84b;
      --amber-hover: #e5a938;
      --teal: #0f766e;
    }

    @keyframes softFade {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .stApp {
      background: var(--canvas);
      color: var(--ink);
      font-family: 'Inter', sans-serif;
    }

    html, body, [class*="css"] {
      font-family: 'Inter', sans-serif;
      color: var(--ink);
    }

    h1, h2, h3, h4, .editorial-title {
      font-family: 'Newsreader', Georgia, serif !important;
      color: var(--ink) !important;
      letter-spacing: -0.02em;
    }

    .block-container {
      max-width: 1380px;
      padding: 2.2rem 3rem 3rem;
      animation: softFade 0.3s ease-out;
    }

    header[data-testid="stHeader"] {
      background: transparent;
    }

    /* Sidebar: Deep Editorial Navy */
    section[data-testid="stSidebar"] {
      background: var(--navy) !important;
      border-right: 1px solid var(--navy-line) !important;
      min-width: 300px !important;
      max-width: 320px !important;
    }
    section[data-testid="stSidebar"] > div {
      padding: 1.8rem 1.4rem;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {
      color: #cbd5e1 !important;
    }

    .sb-brand {
      font-family: 'Newsreader', Georgia, serif;
      font-size: 32px;
      font-weight: 700;
      color: #ffffff;
      line-height: 1.05;
      margin: 0;
    }
    .sb-kicker {
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--amber);
      margin-top: 6px;
      margin-bottom: 24px;
    }
    .sb-label {
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: #94a3b8;
      margin: 18px 0 7px;
    }
    .sb-label span {
      text-transform: none;
      letter-spacing: 0;
      font-weight: 400;
      color: #64748b;
      margin-left: 4px;
    }

    section[data-testid="stSidebar"] .stTextInput input,
    section[data-testid="stSidebar"] .stTextArea textarea,
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
      background: var(--navy-input) !important;
      color: #f8fafc !important;
      border: 1px solid var(--navy-line) !important;
      border-radius: 6px !important;
    }
    section[data-testid="stSidebar"] .stTextInput input::placeholder,
    section[data-testid="stSidebar"] .stTextArea textarea::placeholder {
      color: #64748b !important;
    }

    /* Sidebar Primary Button: Warm Gold */
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
      background: var(--amber) !important;
      color: var(--navy) !important;
      border: none !important;
      border-radius: 6px !important;
      font-weight: 700 !important;
      min-height: 42px;
      transition: background 0.18s ease, transform 0.18s ease;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
      background: var(--amber-hover) !important;
      transform: translateY(-1px);
    }

    /* Main Header */
    .doc-kicker {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: var(--teal);
      margin-bottom: 6px;
    }
    .doc-title {
      font-family: 'Newsreader', Georgia, serif;
      font-size: clamp(34px, 3.8vw, 48px);
      font-weight: 600;
      color: var(--ink);
      line-height: 1.08;
      margin: 0 0 22px;
    }

    /* Underline Tabs */
    div[data-baseweb="tab-list"] {
      gap: 26px;
      background: transparent !important;
      border-bottom: 1px solid var(--line) !important;
      padding: 0 !important;
      margin-bottom: 28px;
    }
    button[data-baseweb="tab"] {
      background: transparent !important;
      border: none !important;
      border-radius: 0 !important;
      padding: 10px 2px 12px !important;
      color: var(--muted) !important;
      font-weight: 500 !important;
      font-size: 14.5px !important;
      transition: color 0.18s ease;
    }
    button[data-baseweb="tab"]:hover {
      color: var(--ink) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
      color: var(--ink) !important;
      font-weight: 600 !important;
      border-bottom: 2px solid var(--teal) !important;
    }
    div[data-baseweb="tab-highlight"] {
      display: none !important;
    }

    /* Metric Strip */
    .stat-box {
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px 16px;
    }
    .stat-num {
      font-family: 'Newsreader', Georgia, serif;
      font-size: 28px;
      font-weight: 600;
      color: var(--ink);
      line-height: 1.1;
    }
    .stat-lbl {
      font-size: 12px;
      color: var(--muted);
      margin-top: 4px;
    }

    /* Empty / Start State */
    .start-heading {
      font-family: 'Newsreader', Georgia, serif;
      font-size: 32px;
      font-weight: 500;
      color: var(--ink);
      margin: 8px 0 8px;
    }
    .start-sub {
      color: var(--muted);
      font-size: 15px;
      line-height: 1.6;
      max-width: 640px;
      margin-bottom: 22px;
    }
    .try-kicker {
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 10px;
    }

    /* Main Buttons */
    .stButton > button, .stDownloadButton > button {
      border-radius: 6px;
      border: 1px solid #cbd5e1;
      background: var(--paper);
      color: var(--ink);
      font-weight: 600;
      transition: border-color 0.18s ease, background 0.18s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
      border-color: var(--navy);
      background: #f1f5f9;
    }
    .stButton > button[kind="primary"] {
      background: var(--navy) !important;
      color: #ffffff !important;
      border-color: var(--navy) !important;
    }

    .sb-divider {
      border: none;
      border-top: 1px solid var(--navy-line);
      margin: 24px 0 14px;
    }
    .sb-note {
      font-size: 11.5px;
      line-height: 1.55;
      color: #94a3b8 !important;
      margin-top: 8px;
    }
    .sb-step {
      font-size: 12.5px;
      color: #cbd5e1;
      padding: 4px 0;
    }
    .sb-step.done {
      color: var(--amber);
      font-weight: 600;
    }
    .team-card {
      font-size: 12.5px;
      line-height: 1.8;
      color: #cbd5e1;
    }
    .team-card strong {
      color: #ffffff;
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


@st.cache_data(ttl=900, show_spinner=False)
def cached_search_papers(topic: str, limit: int):
    return search_research_papers(topic, limit)


def show_result(content):
    with st.container(border=True):
        st.markdown(content)


def safe_filename(topic):
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", topic or "ReOrcha_Research_Report")
    return slug.strip("_") or "ReOrcha_Research_Report"


def run_search(query_topic: str, limit: int):
    cleaned = (query_topic or "").strip()
    if not cleaned:
        st.warning("Please enter a research topic first.")
        return
    try:
        with st.spinner("Searching OpenAlex..."):
            papers = cached_search_papers(cleaned, limit)
        st.session_state.topic = cleaned
        st.session_state.papers = papers or []
        st.session_state.literature = ""
        st.session_state.evolution = ""
        st.session_state.monitor = None
        st.session_state.gaps = ""
        st.session_state.report = ""
        if papers:
            st.success(f"Retrieved {len(papers)} papers.")
        else:
            st.warning("No matching papers found.")
    except Exception as exc:
        st.error(f"Literature search failed: {exc}")


# Sync secrets to environment without exposing provider branding
if not os.environ.get("GEMINI_API_KEY") and "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = str(st.secrets["GEMINI_API_KEY"]).strip()

# -----------------------------------------------------------------------------
# Sidebar
# -----------------------------------------------------------------------------
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    st.markdown('<div class="sb-brand">ReOrcha</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-kicker">Literature Workspace</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-label">Research Topic</div>', unsafe_allow_html=True)
    topic_input = st.text_area(
        "Research Topic",
        value=st.session_state.topic,
        placeholder="e.g. urban heat islands",
        height=76,
        label_visibility="collapsed",
    )

    st.markdown('<div class="sb-label">Papers to Fetch</div>', unsafe_allow_html=True)
    paper_limit = st.selectbox(
        "Papers to Fetch",
        [10, 20, 30, 40, 50],
        index=2,
        label_visibility="collapsed",
    )

    if st.button("Search papers", type="primary", use_container_width=True):
        run_search(topic_input, paper_limit)

    st.markdown('<hr class="sb-divider">', unsafe_allow_html=True)

    st.markdown('<div class="sb-label">Workspace Key <span>optional</span></div>', unsafe_allow_html=True)
    if not os.environ.get("GEMINI_API_KEY"):
        user_key = st.text_input(
            "Workspace Key",
            type="password",
            placeholder="Paste your key",
            label_visibility="collapsed",
        )
        if user_key.strip():
            os.environ["GEMINI_API_KEY"] = user_key.strip()
            st.success("Key active for this session.")
    else:
        st.caption("Configured via deployment secrets.")

    st.markdown(
        '<div class="sb-note">Needed for Evolution summaries, Gaps and the Report. '
        'Kept in this tab only, never stored.</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<hr class="sb-divider">', unsafe_allow_html=True)
    st.markdown('<div class="sb-label">Pipeline Progress</div>', unsafe_allow_html=True)
    steps = [
        ("Library", bool(st.session_state.papers)),
        ("Evolution", bool(st.session_state.evolution)),
        ("Monitor", bool(st.session_state.monitor)),
        ("Gaps", bool(st.session_state.gaps)),
        ("Report", bool(st.session_state.report)),
    ]
    for label, done in steps:
        cls = "sb-step done" if done else "sb-step"
        mark = "✓" if done else "·"
        st.markdown(f'<div class="{cls}">{mark} {label}</div>', unsafe_allow_html=True)

    with st.expander("Project & team"):
        st.markdown(
            '<div class="team-card"><strong>ReOrcha</strong><br>'
            'Muhammad Hammad Hafeez<br>Muhammad Ali Raza<br>Muhammad Aqeel<br><br>'
            '<strong>Supervisor</strong><br>Dr. Javed Rashid<br>University of Okara</div>',
            unsafe_allow_html=True,
        )

papers = st.session_state.papers
current_topic = st.session_state.topic

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.markdown('<div class="doc-kicker">ReOrcha</div>', unsafe_allow_html=True)
heading_text = html.escape(current_topic) if current_topic else "Find the literature"
st.markdown(f'<div class="doc-title">{heading_text}</div>', unsafe_allow_html=True)

if papers:
    years = [p.get("year") for p in papers if p.get("year")]
    citations = sum((p.get("citations") or 0) for p in papers)
    abstracts = sum(bool(p.get("abstract")) for p in papers)
    c1, c2, c3, c4 = st.columns(4)
    for col, num, lbl in [
        (c1, str(len(papers)), "Papers retrieved"),
        (c2, f"{min(years)}–{max(years)}" if years else "N/A", "Publication span"),
        (f"{citations:,}", "Total citations"),
        (str(abstracts), "Abstracts available"),
    ]:
        with col:
            st.markdown(
                f'<div class="stat-box"><div class="stat-num">{num}</div><div class="stat-lbl">{lbl}</div></div>',
                unsafe_allow_html=True,
            )
    st.write("")

tabs = st.tabs(["Library", "Evolution", "Monitor", "Gaps", "Report"])

# 1. Library
with tabs[0]:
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

        col_dl, col_run = st.columns([1, 1])
        with col_dl:
            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8-sig"),
                f"{safe_filename(current_topic)}_papers.csv",
                "text/csv",
                use_container_width=True,
            )
        with col_run:
            if st.button("Run literature analysis", type="primary", use_container_width=True):
                try:
                    with st.spinner("Analyzing literature..."):
                        st.session_state.literature = literature_discovery_agent(current_topic, papers)
                    st.rerun()
                except Exception as exc:
                    st.error(f"Literature analysis failed: {exc}")

        with st.expander("Read abstracts and open publications"):
            for i, p in enumerate(papers, 1):
                st.markdown(f"**{i}. {p.get('title', 'Untitled')}**")
                st.caption(f"{p.get('authors', 'Authors unavailable')} · {p.get('year') or 'Year unavailable'}")
                st.write(p.get("abstract") or "Abstract unavailable.")
                if p.get("url"):
                    st.markdown(f"[Open publication]({p['url']})")
                if i != len(papers):
                    st.divider()

        if st.session_state.literature:
            st.subheader("Literature synthesis")
            show_result(st.session_state.literature)
    else:
        st.markdown('<div class="start-heading">Start with a topic.</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="start-sub">Search OpenAlex’s open catalogue of scholarly work. Results come back ranked by '
            'relevance, and you can sort, filter, read abstracts and export the list.</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="try-kicker">Try one</div>', unsafe_allow_html=True)
        for sample in [
            "retrieval-augmented generation",
            "urban heat islands",
            "microplastics in freshwater",
        ]:
            if st.button(sample, key=f"sample_{sample}"):
                run_search(sample, paper_limit)

# 2. Evolution
with tabs[1]:
    if papers:
        year_data = pd.DataFrame([{"Year": p.get("year")} for p in papers if p.get("year")])
        if not year_data.empty:
            counts = year_data.groupby("Year").size().reset_index(name="Papers")
            fig = px.bar(counts, x="Year", y="Papers", color_discrete_sequence=["#0f1f38"])
            fig.update_layout(
                plot_bgcolor="#ffffff",
                paper_bgcolor="#ffffff",
                font=dict(color="#0f1f38", family="Inter"),
                margin=dict(l=12, r=12, t=20, b=12),
            )
            st.plotly_chart(fig, use_container_width=True)
        if st.button("Generate evolution analysis", type="primary"):
            try:
                with st.spinner("Tracing evolution..."):
                    st.session_state.evolution = research_evolution_agent(current_topic, papers)
                st.rerun()
            except Exception as exc:
                st.error(f"Evolution analysis failed: {exc}")
        if st.session_state.evolution:
            show_result(st.session_state.evolution)
    else:
        st.info("Search a topic in the sidebar to build the evolution timeline.")

# 3. Monitor
with tabs[2]:
    days = st.selectbox("Monitoring window", [30, 90, 180, 365], index=2, format_func=lambda d: f"Last {d} days")
    if st.button("Check new publications", type="primary"):
        if not papers:
            st.warning("Search a topic first.")
        else:
            try:
                with st.spinner("Monitoring recent publications..."):
                    st.session_state.monitor = research_monitoring_agent(current_topic, papers, days)
                st.rerun()
            except Exception as exc:
                st.error(f"Monitoring failed: {exc}")
    if st.session_state.monitor:
        res = st.session_state.monitor
        st.success(f"{len(res.get('new_papers', []))} new record(s) found.")
        if res.get("analysis"):
            show_result(res["analysis"])

# 4. Gaps
with tabs[3]:
    if st.button("Analyze research gaps", type="primary"):
        if not papers:
            st.warning("Search a topic first.")
        else:
            try:
                with st.spinner("Assessing gaps..."):
                    st.session_state.gaps = research_gap_agent(current_topic, papers)
                st.rerun()
            except Exception as exc:
                st.error(f"Gap assessment failed: {exc}")
    if st.session_state.gaps:
        show_result(st.session_state.gaps)

# 5. Report
with tabs[4]:
    if st.button("Generate complete report", type="primary"):
        if not papers:
            st.warning("Search a topic first.")
        else:
            try:
                with st.spinner("Compiling report..."):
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
        slug = safe_filename(current_topic)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.download_button(
                "Word (.docx)",
                build_docx_bytes(current_topic, st.session_state.report),
                f"{slug}.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
        with c2:
            st.download_button(
                "PDF (.pdf)",
                build_pdf_bytes(current_topic, st.session_state.report),
                f"{slug}.pdf",
                "application/pdf",
                use_container_width=True,
            )
        with c3:
            st.download_button(
                "Markdown (.md)",
                st.session_state.report.encode("utf-8"),
                f"{slug}.md",
                "text/markdown",
                use_container_width=True,
            )
        with c4:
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
                "CSV",
                csv_df.to_csv(index=False).encode("utf-8-sig"),
                f"{slug}_papers.csv",
                "text/csv",
                use_container_width=True,
            )
        show_result(st.session_state.report)
