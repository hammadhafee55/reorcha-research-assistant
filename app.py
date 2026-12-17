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
    page_title="ReOrcha — Research Intelligence Workspace",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =====================================
# CLEAN WHITE & ROYAL BLUE THEME
# =====================================
st.markdown(
    """
<style>
/* Global SaaS Canvas */
.stApp {
    background-color: #f7f9fc;
    color: #0f1f3d;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.block-container {
    max-width: 1440px;
    padding-top: 1.2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #e2e8f0;
}

/* Top Bar */
.topbar {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 14px 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 18px;
}

.topbar-title {
    font-size: 20px;
    font-weight: 750;
    color: #0b1c3e;
    margin: 0;
}

.topbar-sub {
    font-size: 13px;
    color: #5b6b84;
    margin: 2px 0 0 0;
}

.status-pill {
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
}

/* Metric Cards */
.metric-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
}

.metric-value {
    font-size: 28px;
    font-weight: 800;
    color: #0b1c3e;
    line-height: 1.15;
}

.metric-label {
    font-size: 13px;
    color: #64748b;
    margin-top: 4px;
    font-weight: 500;
}

/* Sidebar Pipeline Card */
.pipeline-box {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 12px 14px;
    margin-top: 10px;
}

.pipeline-title {
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: #334155;
    margin-bottom: 8px;
}

.pipeline-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: #1e293b;
    padding: 4px 0;
}

.dot-done {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #2563eb;
    display: inline-block;
}

.dot-pending {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #cbd5e1;
    display: inline-block;
}

/* Creator Card in Sidebar */
.creator-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 13px;
    color: #1e293b;
    line-height: 1.65;
}

.creator-role {
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #1d4ed8;
    margin-bottom: 4px;
}

/* Primary Buttons */
.stButton > button[kind="primary"] {
    background-color: #2563eb;
    border: 1px solid #2563eb;
    color: #ffffff;
    border-radius: 10px;
    font-weight: 600;
}

.stButton > button[kind="primary"]:hover {
    background-color: #1d4ed8;
    border-color: #1d4ed8;
}

/* Secondary / Download Buttons */
.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
    border: 1px solid #cbd5e1;
}

/* Tabs Styling */
button[data-baseweb="tab"] {
    font-weight: 600;
    color: #475569;
    padding: 10px 18px;
    border-radius: 10px 10px 0 0;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #ffffff !important;
    background-color: #2563eb !important;
    border-radius: 10px !important;
}

/* Content Card */
.report-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 24px 28px;
    margin-top: 10px;
}

.footer-text {
    text-align: center;
    font-size: 12.5px;
    color: #64748b;
    padding: 10px 0 4px 0;
}
</style>
""",
    unsafe_allow_html=True,
)

# =====================================
# SESSION STATE
# =====================================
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

# =====================================
# SIDEBAR
# =====================================
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown(
            "<h2 style='color:#0b1c3e;margin-bottom:0;'>ReOrcha</h2>"
            "<p style='color:#64748b;font-size:12px;margin-top:2px;'>"
            "Autonomous Research Intelligence Workspace</p>",
            unsafe_allow_html=True,
        )

    st.divider()

    if not os.environ.get("GEMINI_API_KEY"):
        user_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Or set GEMINI_API_KEY in Hugging Face Space Secrets.",
        )
        if user_key:
            os.environ["GEMINI_API_KEY"] = user_key.strip()

    st.markdown("**RESEARCH WORKSPACE**")

    topic = st.text_area(
        "Research Topic",
        value=st.session_state.topic,
        placeholder="e.g., Explainable Artificial Intelligence in Healthcare",
        height=95,
    )

    paper_limit = st.slider("Paper Limit", 10, 50, 20)

    if st.button("Discover Literature", type="primary", use_container_width=True):
        try:
            with st.spinner("Searching OpenAlex Polite Pool..."):
                papers = search_research_papers(topic, paper_limit)

            st.session_state.topic = topic.strip()
            st.session_state.papers = papers
            st.session_state.literature = ""
            st.session_state.evolution = ""
            st.session_state.monitor = None
            st.session_state.gaps = ""
            st.session_state.report = ""

            if not papers:
                st.warning("No papers found for this topic.")
            else:
                st.success(f"{len(papers)} papers retrieved.")
        except Exception as e:
            st.error(str(e))

    def _dot(done: bool) -> str:
        return "dot-done" if done else "dot-pending"

    lit_done = bool(st.session_state.literature)
    evo_done = bool(st.session_state.evolution)
    mon_done = bool(st.session_state.monitor)
    gap_done = bool(st.session_state.gaps)
    rep_done = bool(st.session_state.report)

    st.markdown(
        f"""
        <div class="pipeline-box">
            <div class="pipeline-title">Multi-Agent Pipeline</div>
            <div class="pipeline-item">
                <span class="{_dot(lit_done)}"></span>
                <span>Literature Discovery Agent</span>
            </div>
            <div class="pipeline-item">
                <span class="{_dot(evo_done)}"></span>
                <span>Evolution Tracker Agent</span>
            </div>
            <div class="pipeline-item">
                <span class="{_dot(mon_done)}"></span>
                <span>Research Monitor Agent</span>
            </div>
            <div class="pipeline-item">
                <span class="{_dot(gap_done)}"></span>
                <span>Gap Assessment Agent</span>
            </div>
            <div class="pipeline-item">
                <span class="{_dot(rep_done)}"></span>
                <span>Report Generation Agent</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    with st.expander("About Creators", expanded=False):
        st.markdown(
            """
            <div class="creator-card">
                <div class="creator-role">Creators</div>
                <div>• Muhammad Hammad Hafeez</div>
                <div>• Muhammad Ali Raza</div>
                <div>• Muhammad Aqeel</div>
                <hr style="border:none;border-top:1px solid #e2e8f0;margin:10px 0;">
                <div class="creator-role">Supervised By</div>
                <div><strong>Dr. Javed Rashid</strong></div>
                <div style="color:#475569;font-size:12.5px;">
                    Associate Professor<br>
                    University of Okara
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# =====================================
# TOP BAR HEADER
# =====================================
active_status = (
    "Gemini Active"
    if os.environ.get("GEMINI_API_KEY")
    else "Add GEMINI_API_KEY"
)

st.markdown(
    f"""
<div class="topbar">
    <div>
        <p class="topbar-title">Research Intelligence Workspace</p>
        <p class="topbar-sub">
            Agentic AI-Based Autonomous Research Assistant &nbsp;|&nbsp;
            Discover, Track, Monitor &amp; Assess
        </p>
    </div>
    <div class="status-pill">● {active_status}</div>
</div>
""",
    unsafe_allow_html=True,
)

papers = st.session_state.papers
current_topic = st.session_state.topic

# =====================================
# DASHBOARD METRICS
# =====================================
if papers:
    years = [p["year"] for p in papers if p["year"]]
    year_range = f"{min(years)}–{max(years)}" if years else "N/A"

    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        (c1, f"{len(papers)}", "Research Papers"),
        (c2, f"{len(set(years))}", f"Publication Years ({year_range})"),
        (c3, f"{sum(p['citations'] for p in papers):,}", "Total Citations"),
        (c4, f"{sum(bool(p['abstract']) for p in papers)}", "Available Abstracts"),
    ]

    for col, value, label in metrics:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-value">{value}</div>
                    <div class="metric-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.write("")

# =====================================
# APPLICATION TABS
# =====================================
tabs = st.tabs([
    "Literature Library",
    "Evolution Tracker",
    "Research Monitor",
    "Gap Assessment",
    "Final Report",
])

# =====================================
# TAB 1: LITERATURE LIBRARY
# =====================================
with tabs[0]:
    st.subheader("Literature Discovery")

    if papers:
        df = pd.DataFrame([
            {
                "Title": p["title"],
                "Year": p["year"],
                "Authors": p["authors"],
                "Citations": p["citations"],
                "Venue": p["venue"],
            }
            for p in papers
        ])

        st.dataframe(df, use_container_width=True, hide_index=True)

        col_dl, col_run = st.columns([1, 1])
        with col_dl:
            st.download_button(
                "Download Paper Library CSV",
                df.to_csv(index=False),
                "research_papers.csv",
                "text/csv",
                use_container_width=True,
            )
        with col_run:
            if st.button(
                "Run Literature Agent",
                key="literature_button",
                type="primary",
                use_container_width=True,
            ):
                try:
                    with st.spinner("Analyzing literature..."):
                        st.session_state.literature = literature_discovery_agent(
                            current_topic, papers
                        )
                        st.rerun()
                except Exception as e:
                    st.error(str(e))

        with st.expander("View paper abstracts"):
            for p in papers:
                st.markdown(f"#### {p['title']}")
                st.write(p["abstract"] or "Abstract unavailable.")
                st.markdown(f"[Open publication]({p['url']})")
                st.divider()

        if st.session_state.literature:
            st.markdown('<div class="report-card">', unsafe_allow_html=True)
            st.markdown(st.session_state.literature)
            st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info(
            "Enter a research topic in the sidebar and click **Discover"
            " Literature** to begin."
        )

# =====================================
# TAB 2: EVOLUTION TRACKER
# =====================================
with tabs[1]:
    st.subheader("Research Evolution Tracker")

    if papers:
        year_data = pd.DataFrame([{"Year": p["year"]} for p in papers if p["year"]])

        if not year_data.empty:
            year_counts = (
                year_data.groupby("Year").size().reset_index(name="Papers")
            )
            fig = px.bar(
                year_counts,
                x="Year",
                y="Papers",
                title="Publication Timeline",
                color_discrete_sequence=["#2563eb"],
            )
            fig.update_layout(
                plot_bgcolor="#ffffff",
                paper_bgcolor="#ffffff",
                margin=dict(l=20, r=20, t=45, b=20),
            )
            st.plotly_chart(fig, use_container_width=True)

        if st.button("Generate Evolution Analysis", type="primary"):
            try:
                with st.spinner("Tracking research evolution..."):
                    st.session_state.evolution = research_evolution_agent(
                        current_topic, papers
                    )
                    st.rerun()
            except Exception as e:
                st.error(str(e))

        if st.session_state.evolution:
            st.markdown('<div class="report-card">', unsafe_allow_html=True)
            st.markdown(st.session_state.evolution)
            st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("Retrieve literature first.")

# =====================================
# TAB 3: RESEARCH MONITOR
# =====================================
with tabs[2]:
    st.subheader("Research Monitoring")

    days = st.selectbox("Monitoring period (days)", [30, 90, 180, 365], index=2)

    if st.button("Check New Publications", type="primary"):
        if not papers:
            st.warning("Retrieve literature first.")
        else:
            try:
                with st.spinner("Monitoring recent publications..."):
                    st.session_state.monitor = research_monitoring_agent(
                        current_topic, papers, days
                    )
                    st.rerun()
            except Exception as e:
                st.error(str(e))

    if st.session_state.monitor:
        result = st.session_state.monitor
        st.success(f"{len(result['new_papers'])} new records found.")

        st.markdown('<div class="report-card">', unsafe_allow_html=True)
        st.markdown(result["analysis"])
        st.markdown("</div>", unsafe_allow_html=True)

        if result["new_papers"]:
            st.markdown("#### Newly Retrieved Papers")
            for paper in result["new_papers"]:
                st.markdown(
                    f"- **{paper['title']}** ({paper['year']}) — [Open"
                    f" publication]({paper['url']})"
                )

# =====================================
# TAB 4: GAP ASSESSMENT
# =====================================
with tabs[3]:
    st.subheader("Research Gap Assessment")
    st.warning(
        "Potential research gaps are analytical suggestions, not proof of"
        " absolute novelty."
    )

    if st.button("Analyze Research Gaps", type="primary"):
        if not papers:
            st.warning("Retrieve literature first.")
        else:
            try:
                with st.spinner("Assessing research gaps..."):
                    st.session_state.gaps = research_gap_agent(current_topic, papers)
                    st.rerun()
            except Exception as e:
                st.error(str(e))

    if st.session_state.gaps:
        st.markdown('<div class="report-card">', unsafe_allow_html=True)
        st.markdown(st.session_state.gaps)
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================
# TAB 5: FINAL REPORT
# =====================================
with tabs[4]:
    st.subheader("Research Intelligence Report")

    if st.button("Generate Complete Report", type="primary"):
        if not papers:
            st.warning("Retrieve papers first.")
        else:
            try:
                with st.spinner("Compiling academic report..."):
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
                st.error(str(e))

    if st.session_state.report:
        safe_slug = (
            "".join(
                ch if ch.isalnum() or ch in ("-", "_") else "_"
                for ch in (current_topic or "ReOrcha_Research_Report")
            ).strip("_")
            or "ReOrcha_Research_Report"
        )

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            docx_bytes = build_docx_bytes(current_topic, st.session_state.report)
            st.download_button(
                "Download Word (.docx)",
                docx_bytes,
                f"{safe_slug}.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
        with col2:
            pdf_bytes = build_pdf_bytes(current_topic, st.session_state.report)
            st.download_button(
                "Download PDF (.pdf)",
                pdf_bytes,
                f"{safe_slug}.pdf",
                "application/pdf",
                use_container_width=True,
            )
        with col3:
            st.download_button(
                "Download Markdown (.md)",
                st.session_state.report,
                f"{safe_slug}.md",
                "text/markdown",
                use_container_width=True,
            )
        with col4:
            csv_df = pd.DataFrame([
                {
                    "Title": p["title"],
                    "Year": p["year"],
                    "Authors": p["authors"],
                    "Citations": p["citations"],
                    "URL": p["url"],
                }
                for p in papers
            ])
            st.download_button(
                "Download Paper CSV",
                csv_df.to_csv(index=False),
                f"{safe_slug}_papers.csv",
                "text/csv",
                use_container_width=True,
            )

        st.markdown('<div class="report-card">', unsafe_allow_html=True)
        st.markdown(st.session_state.report)
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================
# FOOTER
# =====================================
st.divider()
st.markdown(
    '<div class="footer-text">ReOrcha &nbsp;|&nbsp; Agentic AI Research'
    " Intelligence Workspace</div>",
    unsafe_allow_html=True,
    )
