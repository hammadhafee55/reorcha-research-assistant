import os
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
    page_icon="assets/reorcha_logo.png" if os.path.exists(LOGO_PATH) else "📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------
# DESIGN SYSTEM
# ---------------------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --navy: #14243A;
        --navy-2: #1D3553;
        --blue: #315F9B;
        --blue-hover: #254D80;
        --blue-soft: #EAF1F9;
        --ink: #243449;
        --muted: #6B7A8D;
        --line: #E2E8EF;
        --canvas: #F4F6F9;
        --surface: #FFFFFF;
        --success: #287653;
        --success-bg: #EAF5EF;
        --warning: #956B25;
        --warning-bg: #FBF5E8;
    }

    html, body, [class*="css"] {
        font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI",
                     Roboto, Helvetica, Arial, sans-serif;
        color: var(--ink);
    }

    .stApp {
        background: var(--canvas);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: rgba(244, 246, 249, 0.94);
    }

    .block-container {
        max-width: 1480px;
        padding-top: 1.45rem;
        padding-bottom: 2.5rem;
        padding-left: clamp(1rem, 3vw, 2.5rem);
        padding-right: clamp(1rem, 3vw, 2.5rem);
    }

    section[data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid var(--line);
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1.25rem;
    }

    /* Brand */
    .brand-fallback {
        color: var(--navy);
        font-size: 1.65rem;
        font-weight: 780;
        letter-spacing: -0.055em;
        margin: 0;
        line-height: 1.1;
    }

    .brand-caption {
        color: var(--muted);
        font-size: 0.73rem;
        margin-top: 0.35rem;
        letter-spacing: 0.025em;
    }

    .eyebrow {
        color: var(--blue);
        font-size: 0.69rem;
        font-weight: 750;
        letter-spacing: 0.105em;
        text-transform: uppercase;
        margin: 0 0 0.45rem 0;
    }

    .page-title {
        color: var(--navy);
        font-size: clamp(1.45rem, 2.5vw, 2rem);
        line-height: 1.2;
        font-weight: 760;
        letter-spacing: -0.045em;
        margin: 0;
    }

    .page-description {
        color: var(--muted);
        font-size: 0.91rem;
        line-height: 1.55;
        margin-top: 0.45rem;
        max-width: 760px;
    }

    .top-header {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 15px;
        padding: 1.25rem 1.45rem;
        margin-bottom: 1.35rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 2px 8px rgba(20, 36, 58, 0.025);
    }

    .status {
        display: inline-flex;
        align-items: center;
        gap: 0.48rem;
        white-space: nowrap;
        border: 1px solid #D9E5F2;
        background: #F3F7FC;
        color: var(--blue);
        padding: 0.48rem 0.78rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }

    .status-dot {
        width: 7px;
        height: 7px;
        background: #3A8A67;
        border-radius: 50%;
        display: inline-block;
    }

    .status-dot.off {
        background: #B77935;
    }

    /* Metrics */
    .metric-card {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 13px;
        padding: 1rem 1.1rem;
        min-height: 106px;
        box-shadow: 0 2px 8px rgba(20, 36, 58, 0.025);
    }

    .metric-label {
        color: var(--muted);
        font-size: 0.76rem;
        font-weight: 600;
        line-height: 1.35;
        margin-bottom: 0.55rem;
    }

    .metric-value {
        color: var(--navy);
        font-size: clamp(1.45rem, 2.5vw, 1.9rem);
        font-weight: 780;
        line-height: 1.1;
        letter-spacing: -0.045em;
        overflow-wrap: anywhere;
    }

    .section-heading {
        color: var(--navy);
        font-size: 1.12rem;
        font-weight: 730;
        letter-spacing: -0.025em;
        margin: 0 0 0.25rem 0;
    }

    .section-subtitle {
        color: var(--muted);
        font-size: 0.82rem;
        margin: 0 0 0.9rem 0;
        line-height: 1.5;
    }

    .content-card {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 13px;
        padding: 1.15rem 1.3rem;
        margin: 0.65rem 0 1rem 0;
        box-shadow: 0 2px 8px rgba(20, 36, 58, 0.025);
    }

    .pipeline-card {
        background: #F8FAFC;
        border: 1px solid var(--line);
        border-radius: 11px;
        padding: 0.9rem 0.95rem;
        margin-top: 0.55rem;
    }

    .pipeline-heading {
        color: var(--navy);
        font-size: 0.69rem;
        font-weight: 780;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        margin-bottom: 0.55rem;
    }

    .pipeline-row {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        color: #405166;
        font-size: 0.77rem;
        padding: 0.31rem 0;
        line-height: 1.35;
    }

    .pipeline-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex: 0 0 8px;
        background: #C8D1DC;
    }

    .pipeline-dot.done {
        background: #3A8A67;
        box-shadow: 0 0 0 3px #E5F1EA;
    }

    .creator-card {
        background: #F8FAFC;
        border: 1px solid var(--line);
        border-radius: 10px;
        padding: 0.9rem;
        color: #405166;
        font-size: 0.8rem;
        line-height: 1.75;
    }

    .creator-label {
        color: var(--blue);
        font-size: 0.66rem;
        font-weight: 780;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        margin: 0.1rem 0 0.25rem 0;
    }

    .footer {
        color: #8793A2;
        text-align: center;
        font-size: 0.73rem;
        padding: 1.2rem 0 0.2rem 0;
    }

    /* Streamlit controls */
    .stButton > button,
    .stDownloadButton > button {
        border-radius: 8px;
        min-height: 2.55rem;
        font-weight: 650;
        font-size: 0.83rem;
        border: 1px solid #D5DEE8;
        transition: background 0.15s ease, border 0.15s ease;
    }

    .stButton > button[kind="primary"] {
        background: var(--blue);
        border-color: var(--blue);
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"]:hover {
        background: var(--blue-hover);
        border-color: var(--blue-hover);
        color: #FFFFFF;
    }

    .stDownloadButton > button:hover,
    .stButton > button:not([kind="primary"]):hover {
        border-color: #9CB2CB;
        color: var(--navy);
        background: #F7FAFD;
    }

    .stTextArea textarea,
    .stTextInput input,
    [data-baseweb="select"] > div {
        border-radius: 8px !important;
        border-color: #D5DEE8 !important;
        background: #FFFFFF !important;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 10px;
        overflow: hidden;
    }

    button[data-baseweb="tab"] {
        color: #65758A;
        font-size: 0.83rem;
        font-weight: 650;
        padding: 0.7rem 1rem;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--blue) !important;
        border-bottom-color: var(--blue) !important;
    }

    div[data-testid="stAlert"] {
        border-radius: 9px;
    }

    div[data-testid="stExpander"] {
        border: 1px solid var(--line);
        border-radius: 9px;
        background: #FFFFFF;
    }

    hr {
        border-color: var(--line);
    }

    /* Responsive layout */
    @media (max-width: 760px) {
        .block-container {
            padding-top: 0.8rem;
            padding-left: 0.85rem;
            padding-right: 0.85rem;
        }

        .top-header {
            align-items: flex-start;
            flex-direction: column;
            padding: 1rem;
            border-radius: 11px;
        }

        .status {
            white-space: normal;
        }

        .metric-card {
            min-height: 88px;
            padding: 0.8rem;
        }

        .metric-label {
            font-size: 0.7rem;
        }

        .metric-value {
            font-size: 1.4rem;
        }

        .content-card {
            padding: 0.9rem;
        }

        button[data-baseweb="tab"] {
            padding: 0.55rem 0.65rem;
            font-size: 0.74rem;
        }

        section[data-testid="stSidebar"] {
            min-width: 0;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# SESSION STATE — SAME WORKFLOW AND KEYS AS THE EXISTING APP
# ---------------------------------------------------------------------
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


def _dot(done: bool) -> str:
    return "done" if done else ""


def render_result(content: str) -> None:
    """Render generated agent output inside the standard report surface."""
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown(content)
    st.markdown("</div>", unsafe_allow_html=True)


def make_safe_filename(topic: str) -> str:
    slug = "".join(
        ch if ch.isalnum() or ch in ("-", "_") else "_"
        for ch in (topic or "ReOrcha_Research_Report")
    ).strip("_")
    return slug or "ReOrcha_Research_Report"


# ---------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown(
            '<p class="brand-fallback">ReOrcha</p>'
            '<p class="brand-caption">RESEARCH INTELLIGENCE WORKSPACE</p>',
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown('<p class="eyebrow">Workspace setup</p>', unsafe_allow_html=True)

    if not os.environ.get("GEMINI_API_KEY"):
        user_key = st.text_input(
            "Gemini API key",
            type="password",
            help="Alternatively, set GEMINI_API_KEY in your Hugging Face Space Secrets.",
            placeholder="Enter your API key",
        )
        if user_key:
            os.environ["GEMINI_API_KEY"] = user_key.strip()

    topic = st.text_area(
        "Research topic",
        value=st.session_state.topic,
        placeholder="e.g. Explainable AI in healthcare",
        height=100,
    )

    paper_limit = st.slider("Maximum papers to retrieve", 10, 50, 20)

    if st.button(
        "Discover literature",
        type="primary",
        use_container_width=True,
    ):
        if not topic.strip():
            st.warning("Please enter a research topic first.")
        elif not os.environ.get("GEMINI_API_KEY"):
            st.warning("Add your Gemini API key to run the research agents.")
        else:
            try:
                with st.spinner("Searching OpenAlex for relevant publications..."):
                    papers = search_research_papers(topic.strip(), paper_limit)

                st.session_state.topic = topic.strip()
                st.session_state.papers = papers
                st.session_state.literature = ""
                st.session_state.evolution = ""
                st.session_state.monitor = None
                st.session_state.gaps = ""
                st.session_state.report = ""

                if not papers:
                    st.warning("No papers were found. Try a broader research topic.")
                else:
                    st.success(f"{len(papers)} papers retrieved successfully.")
                    st.rerun()
            except Exception as e:
                st.error(f"Literature search failed: {e}")

    lit_done = bool(st.session_state.literature)
    evo_done = bool(st.session_state.evolution)
    mon_done = bool(st.session_state.monitor)
    gap_done = bool(st.session_state.gaps)
    rep_done = bool(st.session_state.report)

    st.markdown(
        f"""
        <div class="pipeline-card">
            <div class="pipeline-heading">Research workflow</div>
            <div class="pipeline-row"><span class="pipeline-dot {_dot(lit_done)}"></span>Literature Discovery</div>
            <div class="pipeline-row"><span class="pipeline-dot {_dot(evo_done)}"></span>Research Evolution</div>
            <div class="pipeline-row"><span class="pipeline-dot {_dot(mon_done)}"></span>Publication Monitoring</div>
            <div class="pipeline-row"><span class="pipeline-dot {_dot(gap_done)}"></span>Research Gap Assessment</div>
            <div class="pipeline-row"><span class="pipeline-dot {_dot(rep_done)}"></span>Report Generation</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    with st.expander("Project information", expanded=False):
        st.markdown(
            """
            <div class="creator-card">
                <div class="creator-label">Developed by</div>
                <div>Muhammad Hammad Hafeez</div>
                <div>Muhammad Ali Raza</div>
                <div>Muhammad Aqeel</div>
                <hr>
                <div class="creator-label">Academic supervisor</div>
                <strong>Dr. Javed Rashid</strong><br>
                Associate Professor<br>
                University of Okara
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------
# MAIN HEADER
# ---------------------------------------------------------------------
api_active = bool(os.environ.get("GEMINI_API_KEY"))
status_dot_class = "" if api_active else "off"
status_label = "Gemini API configured" if api_active else "Gemini API key required"

st.markdown(
    f"""
    <div class="top-header">
        <div>
            <p class="eyebrow">ReOrcha / Research workspace</p>
            <h1 class="page-title">Research Intelligence</h1>
            <p class="page-description">
                A structured workspace to discover academic literature,
                examine research evolution, monitor new publications and
                assess potential research opportunities.
            </p>
        </div>
        <div class="status">
            <span class="status-dot {status_dot_class}"></span>
            {status_label}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

papers = st.session_state.papers
current_topic = st.session_state.topic

# ---------------------------------------------------------------------
# OVERVIEW METRICS
# ---------------------------------------------------------------------
if papers:
    years = [p.get("year") for p in papers if p.get("year")]
    citations = sum((p.get("citations") or 0) for p in papers)
    abstracts = sum(bool(p.get("abstract")) for p in papers)
    year_range = f"{min(years)}–{max(years)}" if years else "Not available"

    metric_cols = st.columns(4)
    metrics = [
        (metric_cols[0], f"{len(papers):,}", "Papers retrieved"),
        (metric_cols[1], f"{len(set(years)):,}", f"Publication years · {year_range}"),
        (metric_cols[2], f"{citations:,}", "Total citations"),
        (metric_cols[3], f"{abstracts:,}", "Abstracts available"),
    ]

    for col, value, label in metrics:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.write("")

# ---------------------------------------------------------------------
# APPLICATION NAVIGATION
# ---------------------------------------------------------------------
tabs = st.tabs(
    [
        "Literature Library",
        "Evolution Tracker",
        "Research Monitor",
        "Gap Assessment",
        "Final Report",
    ]
)

# ---------------------------------------------------------------------
# TAB 1 — LITERATURE LIBRARY
# ---------------------------------------------------------------------
with tabs[0]:
    st.markdown('<p class="section-heading">Literature library</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-subtitle">Review retrieved publications and run the literature analysis agent.</p>',
        unsafe_allow_html=True,
    )

    if papers:
        df = pd.DataFrame(
            [
                {
                    "Title": p.get("title", ""),
                    "Year": p.get("year", ""),
                    "Authors": p.get("authors", ""),
                    "Citations": p.get("citations", 0),
                    "Venue": p.get("venue", ""),
                }
                for p in papers
            ]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Title": st.column_config.TextColumn("Title", width="large"),
                "Authors": st.column_config.TextColumn("Authors", width="medium"),
                "Venue": st.column_config.TextColumn("Publication venue", width="medium"),
            },
        )

        col_download, col_agent = st.columns(2)
        with col_download:
            st.download_button(
                "Download paper library (CSV)",
                df.to_csv(index=False),
                "research_papers.csv",
                "text/csv",
                use_container_width=True,
            )
        with col_agent:
            if st.button(
                "Run literature analysis",
                key="literature_button",
                type="primary",
                use_container_width=True,
            ):
                try:
                    with st.spinner("Analyzing the retrieved literature..."):
                        st.session_state.literature = literature_discovery_agent(
                            current_topic, papers
                        )
                    st.rerun()
                except Exception as e:
                    st.error(f"Literature analysis failed: {e}")

        with st.expander("Browse paper abstracts and publication links"):
            for index, paper in enumerate(papers, start=1):
                st.markdown(f"**{index}. {paper.get('title', 'Untitled paper')}**")
                st.caption(
                    f"{paper.get('year') or 'Year unavailable'} · "
                    f"{paper.get('authors') or 'Authors unavailable'}"
                )
                st.write(paper.get("abstract") or "Abstract unavailable.")
                if paper.get("url"):
                    st.markdown(f"[View publication]({paper['url']})")
                st.divider()

        if st.session_state.literature:
            render_result(st.session_state.literature)
    else:
        st.info(
            "Your literature library is empty. Enter a research topic in the "
            "sidebar and select **Discover literature** to retrieve publications."
        )

# ---------------------------------------------------------------------
# TAB 2 — RESEARCH EVOLUTION
# ---------------------------------------------------------------------
with tabs[1]:
    st.markdown('<p class="section-heading">Research evolution tracker</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-subtitle">Explore publication activity over time and generate an AI-assisted evolution analysis.</p>',
        unsafe_allow_html=True,
    )

    if papers:
        year_data = pd.DataFrame(
            [{"Year": p.get("year")} for p in papers if p.get("year")]
        )

        if not year_data.empty:
            year_counts = (
                year_data.groupby("Year")
                .size()
                .reset_index(name="Publications")
                .sort_values("Year")
            )

            fig = px.bar(
                year_counts,
                x="Year",
                y="Publications",
                title="Publication activity by year",
                color_discrete_sequence=["#315F9B"],
            )
            fig.update_layout(
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                font=dict(family="Inter, Arial, sans-serif", color="#405166"),
                title_font=dict(size=16, color="#14243A"),
                margin=dict(l=15, r=15, t=55, b=15),
                xaxis=dict(showgrid=False, title="Publication year"),
                yaxis=dict(showgrid=True, gridcolor="#E9EEF3", title="Number of papers"),
                bargap=0.32,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Publication years are not available for the retrieved papers.")

        if st.button("Generate evolution analysis", type="primary"):
            try:
                with st.spinner("Examining how the research area has evolved..."):
                    st.session_state.evolution = research_evolution_agent(
                        current_topic, papers
                    )
                st.rerun()
            except Exception as e:
                st.error(f"Evolution analysis failed: {e}")

        if st.session_state.evolution:
            render_result(st.session_state.evolution)
    else:
        st.info("Retrieve research papers first to explore the evolution of a topic.")

# ---------------------------------------------------------------------
# TAB 3 — RESEARCH MONITOR
# ---------------------------------------------------------------------
with tabs[2]:
    st.markdown('<p class="section-heading">Research monitoring</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-subtitle">Check for recently published work related to your selected research topic.</p>',
        unsafe_allow_html=True,
    )

    days = st.selectbox(
        "Publication monitoring period",
        [30, 90, 180, 365],
        index=2,
        format_func=lambda value: f"Last {value} days",
    )

    if st.button("Check new publications", type="primary"):
        if not papers:
            st.warning("Retrieve literature first.")
        else:
            try:
                with st.spinner("Checking for recent publications..."):
                    st.session_state.monitor = research_monitoring_agent(
                        current_topic, papers, days
                    )
                st.rerun()
            except Exception as e:
                st.error(f"Research monitoring failed: {e}")

    if st.session_state.monitor:
        result = st.session_state.monitor
        new_papers = result.get("new_papers", [])

        st.success(f"{len(new_papers)} new records found.")
        if result.get("analysis"):
            render_result(result["analysis"])

        if new_papers:
            st.markdown("#### Recently retrieved publications")
            for paper in new_papers:
                title = paper.get("title", "Untitled paper")
                year = paper.get("year") or "Year unavailable"
                url = paper.get("url")
                if url:
                    st.markdown(f"- **{title}** ({year}) — [View publication]({url})")
                else:
                    st.markdown(f"- **{title}** ({year})")
        else:
            st.info("No additional records were returned for this monitoring period.")

# ---------------------------------------------------------------------
# TAB 4 — GAP ASSESSMENT
# ---------------------------------------------------------------------
with tabs[3]:
    st.markdown('<p class="section-heading">Research gap assessment</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-subtitle">Identify potential underexplored areas from the retrieved research literature.</p>',
        unsafe_allow_html=True,
    )

    st.warning(
        "Research gaps generated by this system are analytical suggestions. "
        "They should be validated through further literature review and expert assessment."
    )

    if st.button("Analyze potential research gaps", type="primary"):
        if not papers:
            st.warning("Retrieve literature first.")
        else:
            try:
                with st.spinner("Assessing patterns and potential gaps in the literature..."):
                    st.session_state.gaps = research_gap_agent(
                        current_topic, papers
                    )
                st.rerun()
            except Exception as e:
                st.error(f"Gap assessment failed: {e}")

    if st.session_state.gaps:
        render_result(st.session_state.gaps)
    elif papers:
        st.info("Run the gap assessment to generate potential research directions.")

# ---------------------------------------------------------------------
# TAB 5 — FINAL REPORT
# ---------------------------------------------------------------------
with tabs[4]:
    st.markdown('<p class="section-heading">Research intelligence report</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-subtitle">Combine the available agent outputs into a consolidated research report.</p>',
        unsafe_allow_html=True,
    )

    if st.button("Generate complete report", type="primary"):
        if not papers:
            st.warning("Retrieve research papers first.")
        else:
            try:
                with st.spinner("Compiling the research intelligence report..."):
                    st.session_state.report = research_report_agent(
                        current_topic,
                        papers,
                        st.session_state.literature or "Not generated.",
                        st.session_state.evolution or "Not generated.",
                        (st.session_state.monitor or {}).get(
                            "analysis", "Not generated."
                        ),
                        st.session_state.gaps or "Not generated.",
                    )
                st.rerun()
            except Exception as e:
                st.error(f"Report generation failed: {e}")

    if st.session_state.report:
        safe_slug = make_safe_filename(current_topic)

        col_word, col_pdf, col_md, col_csv = st.columns(4)

        with col_word:
            docx_bytes = build_docx_bytes(
                current_topic, st.session_state.report
            )
            st.download_button(
                "Download Word",
                docx_bytes,
                f"{safe_slug}.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

        with col_pdf:
            pdf_bytes = build_pdf_bytes(
                current_topic, st.session_state.report
            )
            st.download_button(
                "Download PDF",
                pdf_bytes,
                f"{safe_slug}.pdf",
                "application/pdf",
                use_container_width=True,
            )

        with col_md:
            st.download_button(
                "Download Markdown",
                st.session_state.report,
                f"{safe_slug}.md",
                "text/markdown",
                use_container_width=True,
            )

        with col_csv:
            csv_df = pd.DataFrame(
                [
                    {
                        "Title": p.get("title", ""),
                        "Year": p.get("year", ""),
                        "Authors": p.get("authors", ""),
                        "Citations": p.get("citations", 0),
                        "URL": p.get("url", ""),
                    }
                    for p in papers
                ]
            )
            st.download_button(
                "Download paper CSV",
                csv_df.to_csv(index=False),
                f"{safe_slug}_papers.csv",
                "text/csv",
                use_container_width=True,
            )

        render_result(st.session_state.report)
    elif papers:
        st.info(
            "Generate the complete report when you are ready. Any agent sections "
            "you have not run will be marked as not generated in the report input."
        )
    else:
        st.info("Retrieve literature before generating a research report.")

# ---------------------------------------------------------------------
# FOOTER
# ---------------------------------------------------------------------
st.divider()
st.markdown(
    '<div class="footer">ReOrcha · Research Intelligence Workspace</div>',
    unsafe_allow_html=True,
)
