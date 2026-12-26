# Axiom Research

**A multi-agent research assistant that searches the web, analyses
source material, and produces structured research reports.**

Axiom Research is a Python application built with LangChain and
LangGraph. It takes a research question, discovers relevant web pages,
extracts their content, analyses the material, and drafts a report. A
critic step reviews the draft and provides feedback for a bounded
revision cycle.

The project includes a Streamlit interface for interactive research and
a command-line entry point for running the same research pipeline from a
terminal.

## Application Preview

![Axiom Research UI](assets/img.png)
![Axiom Research UI](assets/img_1.png)
![Axiom Research UI](assets/img_2.png)
![Axiom Research UI](assets/img_3.png)

*Axiom Research — Multi-Agent Research Dashboard*

------------------------------------------------------------------------

## Contents

-   [What it does](#what-it-does)
-   [How it works](#how-it-works)
-   [Architecture](#architecture)
-   [Project structure](#project-structure)
-   [Technology stack](#technology-stack)
-   [Getting started](#getting-started)
-   [Configuration](#configuration)
-   [Running the application](#running-the-application)
-   [Research workflow](#research-workflow)
-   [Output](#output)
-   [Current scope and limitations](#current-scope-and-limitations)
-   [Potential improvements](#potential-improvements)
-   [Contributing](#contributing)

------------------------------------------------------------------------

## What it does

Given a question such as:

> How is generative AI changing the software engineering industry?

Axiom Research runs a research workflow that:

1.  Searches the web for relevant pages using Tavily.
2.  Collects page content using a BeautifulSoup-based scraper.
3.  Uses a reader agent to analyse the collected material.
4.  Uses a writer chain to create a structured report.
5.  Uses a critic chain to review the report and provide improvement
    feedback.
6.  Allows a bounded writer--critic revision cycle.
7.  Presents the report, source information, extracted content, and
    critic feedback in the UI.

The goal is to make multi-step research easier to inspect: the report is
produced from collected source material rather than from a single,
unconstrained model response.

## How it works

``` mermaid
flowchart TD
    A[Research question] --> B[Tavily web search]
    B --> C[Filter search results]
    C --> D[BeautifulSoup page scraping]
    D --> E[Reader agent]
    E --> F[Research notes]
    F --> G[Writer chain]
    G --> H[Draft report]
    H --> I[Critic chain]
    I --> J{More revision needed<br/>and iteration limit not reached?}
    J -- Yes --> G
    J -- No --> K[Final research result]
    K --> L[Streamlit UI]
    K --> M[Markdown report via CLI]
```

The workflow is orchestrated using **LangGraph**. Each stage is
represented by a node that reads from and updates a shared research
state.

### Agent and chain responsibilities

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  Search                              Finds candidate pages for the
                                      research question using Tavily.

  Scraper                             Fetches web pages and extracts
                                      readable text.

  Reader agent                        Analyses the supplied page content
                                      and creates research notes.

  Writer chain                        Turns the research notes into a
                                      structured report.

  Critic chain                        Reviews the draft and returns
                                      feedback for improvement.

  LangGraph workflow                  Controls execution order, shared
                                      state, error paths, and the bounded
                                      revision loop.
  -----------------------------------------------------------------------

The search and scraping steps are handled as explicit pipeline stages so
that source URLs and extracted content remain available to the
application.

## Architecture

Axiom Research uses a straightforward pipeline:

**Search → Scrape → Read → Write → Critique**

-   **LangGraph** coordinates the workflow and passes data between nodes
    through `ResearchState`.
-   **LangChain** provides the agent and chain abstractions.
-   **Tavily** discovers relevant web pages.
-   **Requests and BeautifulSoup** retrieve and extract page text.
-   **OpenRouter** provides access to the configured language model.
-   **Streamlit** provides the interactive front end.

The reader analyses content that has already been collected. It does not
independently search or scrape the web. This separation keeps source
discovery and content extraction explicit in the workflow.

## Project structure

The layout below reflects the current project organisation. Some module
names may differ slightly depending on your local version.

``` text
multi-agent-research-system/
│
├── app.py                    # Streamlit user interface
├── main.py                   # Command-line entry point
├── pipeline.py               # Public function for running research
├── requirements.txt          # Python dependencies
├── .env                      # Local API keys (not committed)
├── .gitignore
│
├── agents/
│   ├── __init__.py
│   └── agents.py              # Reader agent, writer chain, critic chain
│
├── tools/
│   ├── __init__.py
│   ├── web_search_tool.py     # Tavily search wrapper
│   └── web_scrape_tool.py     # Web-page extraction
│
├── graph/
│   ├── __init__.py
│   ├── state.py               # Shared ResearchState definition
│   └── workflow.py            # LangGraph nodes and routing
│
└── reports/                   # Generated Markdown reports (CLI)
```

## Technology stack

-   **Python**
-   **LangChain** --- agent and chain abstractions
-   **LangGraph** --- stateful workflow orchestration
-   **OpenRouter** --- language-model access
-   **Tavily** --- web search
-   **Requests** --- HTTP requests for page retrieval
-   **BeautifulSoup4** --- HTML parsing and text extraction
-   **Streamlit** --- web-based user interface
-   **python-dotenv** --- local environment configuration

## Getting started

### 1. Prerequisites

-   Python 3.9 or later
-   A Tavily API key
-   An OpenRouter API key
-   Git (recommended)

### 2. Clone the repository

``` bash
git clone <your-repository-url>
cd multi-agent-research-system
```

Replace `<your-repository-url>` with the URL of your repository.

### 3. Create and activate a virtual environment

**Windows (PowerShell):**

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you have not created `requirements.txt` yet, install the dependencies
used by your current implementation and then generate the file:

``` bash
pip freeze > requirements.txt
```

Use the project's tested dependency versions when setting up another
environment.

### 5. Configure environment variables

Create a `.env` file in the project root:

``` env
OPENROUTER_API_KEY=your_openrouter_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Do not commit `.env` or expose API keys in source code, screenshots,
logs, or public repositories.

## Configuration

The language model is configured in the agent/LLM configuration module.
The current implementation uses an OpenRouter-hosted model. If you
change the model, make sure the selected model is available to your
OpenRouter account and supports the operations required by your agents.

The Tavily client reads `TAVILY_API_KEY` from the environment. The
OpenRouter client reads `OPENROUTER_API_KEY`.

Keep secrets in environment variables rather than hardcoding them.

## Running the application

Run commands from the project root with the virtual environment
activated.

### Streamlit interface

``` bash
streamlit run app.py
```

Open the local URL printed by Streamlit in your browser. Enter a
research question and start the workflow.

The interface presents the generated report alongside the available
source details and critic feedback. It also provides a Markdown download
of the report.

### Command-line interface

``` bash
python main.py
```

The CLI prompts for a research question, executes the same pipeline,
prints a run summary, and saves the report as a Markdown file in the
`reports/` directory.

### Calling the pipeline from Python

The pipeline exposes `run_research_pipeline()`:

``` python
from pipeline import run_research_pipeline

result = run_research_pipeline(
    "How is generative AI transforming software engineering?"
)

print(result.get("status"))
print(result.get("report"))
```

The result is a dictionary containing the research state, including the
report, status, source results, scraped content, and critic feedback.

## Research workflow

### 1. Search

The search stage sends the research question to Tavily and collects
candidate results. Results without usable URLs are excluded.

### 2. Scrape

The scraper retrieves the selected pages and extracts readable text from
their HTML. Pages that fail to load or do not provide enough usable text
can be skipped.

### 3. Read

The reader agent analyses the extracted content and produces research
notes. It is instructed to work from the supplied material, associate
findings with sources, and avoid inventing unsupported facts.

### 4. Write

The writer chain uses the original question and research notes to
produce a structured report. It can also receive feedback from the
critic.

### 5. Critique and revise

The critic chain reviews the draft and returns feedback. The graph can
route the draft back to the writer, subject to the configured iteration
limit. This keeps the revision process bounded.

## Output

A successful run can include:

-   **Research report** --- the generated report in Markdown.
-   **Search results** --- candidate sources returned by Tavily.
-   **Scraped content** --- extracted text from pages that were
    processed.
-   **Critic feedback** --- review comments on the generated report.
-   **Run status** --- indicates whether the workflow completed,
    completed with warnings, or failed.

The CLI saves generated reports under `reports/`. The Streamlit
interface provides a download option.

## Current scope and limitations

Axiom Research is an evolving project. Keep the following limitations in
mind:

-   Search results are candidate sources, not a guarantee of factual
    accuracy or authority.
-   Web scraping depends on page availability, site structure, network
    access, and site restrictions. Some pages may block automated
    requests or return incomplete content.
-   The quality of the report depends on the relevance and quality of
    the pages that were successfully collected.
-   The model may still produce inaccurate or unsupported statements.
    Review important claims against the original sources.
-   The writer--critic loop is bounded by a configured iteration limit;
    it is not an unlimited autonomous review process.
-   The current application is designed as a local research tool, not as
    a hardened public multi-user service.

Always verify important findings using the original sources.

## Potential improvements

Possible next steps for the project include:

-   Add automated tests for workflow nodes and failure scenarios.
-   Improve structured logging and per-stage execution timing.
-   Track model usage and token consumption.
-   Add retry and timeout policies for external requests.
-   Improve source quality assessment and citation traceability.
-   Add caching for repeated searches and page retrieval.
-   Strengthen input validation and protection against unsafe URLs.

These are potential improvements, not claims about features already
implemented.

------------------------------------------------------------------------

## Project status

Axiom Research is an actively evolving project focused on building a
practical, inspectable multi-agent research workflow using LangChain and
LangGraph.
