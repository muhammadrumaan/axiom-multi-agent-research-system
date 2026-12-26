
import re
from datetime import datetime

import streamlit as st

from pipeline import run_research_pipeline
from pathlib import Path


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Axiom Research",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# THEME & STYLING
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --background: #F7F8FA;
        --surface: #FFFFFF;
        --primary: #1E3A5F;
        --accent: #2563EB;
        --text: #1F2937;
        --muted: #64748B;
        --border: #E2E8F0;
        --soft-blue: #EFF6FF;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: var(--text);
    }

    .stApp {
        background: var(--background);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stAppViewContainer"] .main .block-container {
        max-width: 1120px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    /* Header */

    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 1.4rem;
        border-bottom: 1px solid var(--border);
        margin-bottom: 3.2rem;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .brand-icon {
        width: 40px;
        height: 40px;
        border-radius: 11px;
        background: var(--primary);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 21px;
        font-weight: 700;
    }

    .brand-name {
        font-family: 'Manrope', sans-serif;
        font-size: 1.15rem;
        font-weight: 800;
        color: var(--primary);
        letter-spacing: -0.5px;
    }

    .brand-subtitle {
        font-size: 0.65rem;
        color: var(--muted);
        letter-spacing: 1.3px;
        font-weight: 700;
    }

    .workspace-label {
        color: var(--muted);
        font-size: 0.82rem;
        font-weight: 500;
    }

    /* Hero */

    .hero {
        max-width: 760px;
        margin: 0 auto 2.5rem auto;
        text-align: center;
    }

    .eyebrow {
        color: var(--accent);
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 1.7px;
        margin-bottom: 1rem;
    }

    .hero h1 {
        font-family: 'Manrope', sans-serif;
        color: var(--primary);
        font-size: clamp(2.2rem, 5vw, 3.5rem);
        line-height: 1.15;
        letter-spacing: -2px;
        font-weight: 800;
        margin: 0 0 1rem 0;
    }

    .hero p {
        color: var(--muted);
        font-size: 1rem;
        line-height: 1.75;
        max-width: 650px;
        margin: auto;
    }

    /* Research input */

    .input-heading {
        color: var(--primary);
        font-family: 'Manrope', sans-serif;
        font-weight: 700;
        font-size: 1.05rem;
        margin-bottom: 0.4rem;
    }

    .input-description {
        color: var(--muted);
        font-size: 0.85rem;
        margin-bottom: 1rem;
    }

    .stTextArea textarea {
        background: #FFFFFF !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        font-size: 0.96rem !important;
        padding: 0.9rem !important;
    }

    .stTextArea textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 1px var(--accent) !important;
    }

    .stTextArea textarea::placeholder {
        color: #94A3B8 !important;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        background: var(--primary) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--primary) !important;
        border-radius: 9px !important;
        font-weight: 600 !important;
        min-height: 45px;
        transition: background 0.2s ease;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: #294D78 !important;
        border-color: #294D78 !important;
    }

    .stDownloadButton > button {
        background: var(--soft-blue) !important;
        color: var(--primary) !important;
        border: 1px solid #BFDBFE !important;
        border-radius: 9px !important;
        font-weight: 600 !important;
    }

    /* Section headings */

    .section-title {
        font-family: 'Manrope', sans-serif;
        color: var(--primary);
        font-size: 1.15rem;
        font-weight: 750;
        margin: 2.5rem 0 0.9rem 0;
    }

    .section-caption {
        color: var(--muted);
        font-size: 0.83rem;
        margin-top: -0.55rem;
        margin-bottom: 1rem;
    }

    /* Metric cards */

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 11px;
        padding: 1rem 1.15rem;
    }

    div[data-testid="stMetricLabel"] {
        color: var(--muted);
        font-size: 0.78rem;
    }

    div[data-testid="stMetricValue"] {
        color: var(--primary);
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }

    /* Tabs */

    .stTabs [data-baseweb="tab-list"] {
        gap: 22px;
        border-bottom: 1px solid var(--border);
    }

    .stTabs [data-baseweb="tab"] {
        color: var(--muted);
        font-weight: 600;
    }

    .stTabs [aria-selected="true"] {
        color: var(--accent) !important;
    }

    /* Expanders */

    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 10px;
    }

    /* Report */

    .report-meta {
        color: var(--muted);
        font-size: 0.82rem;
        margin-bottom: 1rem;
    }

    .stMarkdown h1,
    .stMarkdown h2,
    .stMarkdown h3 {
        color: var(--primary);
        font-family: 'Manrope', sans-serif;
    }

    .stMarkdown p,
    .stMarkdown li {
        line-height: 1.75;
        color: var(--text);
    }

    .stAlert {
        border-radius: 10px;
    }

    /* Footer */

    .footer {
        text-align: center;
        color: #94A3B8;
        font-size: 0.75rem;
        margin-top: 4rem;
        padding-top: 1.5rem;
        border-top: 1px solid var(--border);
    }

    @media (max-width: 700px) {
        [data-testid="stAppViewContainer"] .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .topbar {
            margin-bottom: 2rem;
        }

        .hero h1 {
            letter-spacing: -1px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HEADER
# ============================================================

logo_path = Path(__file__).parent / "assets" / "axiom-logo.png"

col1, col2 = st.columns([1, 2])

with col1:
    st.image(str(logo_path), width=260)

with col2:
    st.markdown(
        """
        <div style="text-align: right; padding-top: 15px;
                    color: #64748B; font-size: 0.85rem;">
            Multi-Agent Research Workspace
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">INTELLIGENT RESEARCH WORKSPACE</div>
        <h1>Research with clarity.<br>Discover with confidence.</h1>
        <p>
            Turn complex questions into structured research reports.
            Axiom searches the web, analyzes source material, and
            synthesizes findings through a multi-agent AI workflow.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# RESEARCH INPUT
# ============================================================

st.markdown(
    """
    <div class="input-heading">What would you like to research?</div>
    <div class="input-description">
        Enter a research question or explore a topic in detail.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("research_form", clear_on_submit=False):

    query = st.text_area(
        "Research question",
        placeholder=(
            "Example: How is generative AI transforming "
            "software engineering, and what does recent research reveal?"
        ),
        height=115,
        label_visibility="collapsed",
    )

    submitted = st.form_submit_button(
        "✦  Start research",
        use_container_width=True,
    )

st.caption(
    "Tip: Specific questions generally produce more focused research reports."
)


# ============================================================
# EXECUTE RESEARCH
# ============================================================

if submitted:

    if not query.strip():
        st.warning("Please enter a research question before proceeding.")

    else:
        st.session_state["research_result"] = None
        st.session_state["last_query"] = query.strip()

        try:
            with st.spinner(
                "Axiom is searching, analyzing and preparing your report..."
            ):
                result = run_research_pipeline(query.strip())

            st.session_state["research_result"] = result
            st.session_state["research_timestamp"] = datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            )

        except Exception as exc:
            st.error("The research workflow encountered an unexpected error.")

            with st.expander("Technical error details"):
                st.exception(exc)


# ============================================================
# RESULTS
# ============================================================

result = st.session_state.get("research_result")

if result:

    report = result.get("report") or ""
    critique = result.get("feedback") or ""
    search_results = result.get("search_results") or []
    scraped_content = result.get("scraped_content") or []

    status = result.get("status", "unknown")
    error = result.get("error")

    token_usage = result.get("token_usage") or {}

    token_totals = token_usage.get("totals", {})
    token_components = token_usage.get("components", {})

    timestamp = st.session_state.get(
        "research_timestamp", "Recently generated"
    )

    # --------------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Research overview</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Workflow status",
            status.replace("_", " ").title(),
        )

    with col2:
        st.metric(
            "Sources discovered",
            len(search_results),
        )

    with col3:
        st.metric(
            "Pages analyzed",
            len(scraped_content),
        )

    with col4:
        st.metric(
            "Report words",
            f"{len(report.split()):,}" if report else "0",
        )

    st.caption(f"Generated on {timestamp}")

    if status == "completed":
        st.success("Research workflow completed successfully.")

    elif status == "completed_with_warnings":
        st.warning("Research completed with warnings.")

    elif status == "failed":
        st.error("The research workflow failed.")

    elif error:
        st.warning("The workflow encountered an issue.")

    if error:
        with st.expander("View execution details"):
            st.write(error)


    # --------------------------------------------------------
    # TOKEN USAGE
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Token usage & AI consumption</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-caption">'
        'LLM consumption across the research workflow.'
        '</div>',
        unsafe_allow_html=True,
    )

    if token_totals:

        total_input = token_totals.get("input_tokens", 0)
        total_output = token_totals.get("output_tokens", 0)
        total_tokens = token_totals.get("total_tokens", 0)
        total_calls = token_totals.get("llm_calls", 0)

        # Overall token metrics
        token_col1, token_col2, token_col3, token_col4 = st.columns(4)

        with token_col1:
            st.metric(
                "Input tokens",
                f"{total_input:,}"
            )

        with token_col2:
            st.metric(
                "Output tokens",
                f"{total_output:,}"
            )

        with token_col3:
            st.metric(
                "Total tokens",
                f"{total_tokens:,}"
            )

        with token_col4:
            st.metric(
                "LLM calls",
                f"{total_calls:,}"
            )

        st.markdown("#### Component breakdown")

        if token_components:

            component_rows = []

            for component, usage in token_components.items():

                component_rows.append({
                    "Component": component.title(),
                    "Input tokens": usage.get("input_tokens", 0),
                    "Output tokens": usage.get("output_tokens", 0),
                    "Total tokens": usage.get("total_tokens", 0),
                    "LLM calls": usage.get("llm_calls", 0),
                })

            st.dataframe(
                component_rows,
                use_container_width=True,
                hide_index=True,
            )

        if total_calls > 0 and total_tokens == 0:
            st.info(
                "LLM calls were recorded, but token usage metadata "
                "was not returned by the model provider."
            )

    else:
        st.info(
            "Token usage information is not available for this run."
        )


    # --------------------------------------------------------
    # RESEARCH QUESTION
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Research question</div>',
        unsafe_allow_html=True,
    )

    st.info(st.session_state.get("last_query", ""))

    # --------------------------------------------------------
    # RESULTS TABS
    # --------------------------------------------------------

    tab_report, tab_sources, tab_critic = st.tabs(
        ["Research report", "Sources & analysis", "Critic review"]
    )

    # --------------------------------------------------------
    # REPORT TAB
    # --------------------------------------------------------

    with tab_report:

        if report:

            st.markdown(
                '<div class="report-meta">'
                'GENERATED RESEARCH DOCUMENT'
                '</div>',
                unsafe_allow_html=True,
            )

            st.markdown(report)

            safe_filename = re.sub(
                r"[^a-zA-Z0-9]+",
                "_",
                st.session_state.get("last_query", "research")
            ).strip("_").lower()[:45]

            st.download_button(
                label="↓  Download research report",
                data=report,
                file_name=f"axiom_research_{safe_filename}.md",
                mime="text/markdown",
                use_container_width=True,
            )

        else:
            st.info(
                "No research report was generated. "
                "Check the execution status and source analysis."
            )

    # --------------------------------------------------------
    # SOURCES TAB
    # --------------------------------------------------------

    with tab_sources:

        st.markdown("#### Discovered sources")

        if search_results:

            for index, source in enumerate(search_results, start=1):

                title = source.get("title") or "Untitled source"
                url = source.get("url") or ""
                score = source.get("score")

                with st.expander(f"{index}. {title}"):

                    if url:
                        st.markdown(f"**Source URL:** [{url}]({url})")

                    if score is not None:
                        st.caption(f"Tavily relevance score: {score}")

                    st.write(
                        source.get("content") or "No search snippet available."
                    )

        else:
            st.info("No search results available.")

        st.divider()

        st.markdown("#### Scraped webpage content")

        if scraped_content:

            for index, page in enumerate(scraped_content, start=1):

                title = page.get("title") or f"Source {index}"
                url = page.get("url") or ""
                content = page.get("content") or ""

                with st.expander(f"{index}. {title}"):

                    if url:
                        st.markdown(f"**URL:** [{url}]({url})")

                    st.caption(
                        f"Extracted content: {len(content):,} characters"
                    )

                    st.text_area(
                        "Extracted text",
                        value=content,
                        height=220,
                        key=f"scraped_source_{index}",
                        disabled=True,
                    )

        else:
            st.info("No webpage content was successfully scraped.")

    # --------------------------------------------------------
    # CRITIC TAB
    # --------------------------------------------------------

    with tab_critic:

        st.markdown("#### Quality evaluation")

        if critique:
            st.markdown(critique)
        else:
            st.info("No critic feedback is available for this run.")

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    st.divider()

    if st.button("Start a new research session", use_container_width=True):
        st.session_state["research_result"] = None
        st.session_state["last_query"] = ""
        st.rerun()


# ============================================================
# EMPTY STATE
# ============================================================

# ============================================================
# EMPTY STATE
# ============================================================

else:

    st.markdown("---")

    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 1rem;">
            <span style="font-size: 2rem; color: #2563EB;">✦</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "<h3 style='text-align: center; color: #1E3A5F;'>"
        "Your research workspace is ready</h3>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<p style='text-align: center; color: #64748B;'>"
        "Enter a question above to begin your research."
        "</p>",
        unsafe_allow_html=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        AXIOM RESEARCH &nbsp;·&nbsp; MULTI-AGENT INTELLIGENCE
        <br><br>
        Powered by LangGraph, LangChain and Tavily
    </div>
    """,
    unsafe_allow_html=True,
)
