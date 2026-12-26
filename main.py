
from pathlib import Path
from datetime import datetime

from pipeline import run_research_pipeline


def save_report(report: str, query: str) -> str:
    """Save the generated research report as a Markdown file."""

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"research_report_{timestamp}.md"

    report_path = output_dir / filename

    report_path.write_text(report, encoding="utf-8")

    return str(report_path)


def main():

    print("\n" + "=" * 60)
    print("           MULTI-AGENT RESEARCH SYSTEM")
    print("=" * 60)

    query = input("\nEnter your research question: ").strip()

    if not query:
        print("\nError: Research question cannot be empty.")
        return

    try:
        print("\nStarting research pipeline...")
        print("Please wait while the agents process your request.\n")

        result = run_research_pipeline(query)

        print("\n" + "=" * 60)
        print("                 RESEARCH RESULTS")
        print("=" * 60)

        status = result.get("status", "unknown")

        print(f"\nStatus: {status}")
        print(f"Sources discovered: {len(result.get('search_results', []))}")
        print(f"Pages scraped: {len(result.get('scraped_content', []))}")
        print(f"Writing iterations: {result.get('iteration', 0)}")

        if result.get("error"):
            print(f"\nWarning/Error: {result['error']}")

        report = result.get("report", "")

        if report:
            print("\n" + "-" * 60)
            print("RESEARCH REPORT")
            print("-" * 60)
            print(report)

            report_path = save_report(report, query)

            print("\n" + "=" * 60)
            print(f"Report saved successfully: {report_path}")
            print("=" * 60)

        else:
            print("\nNo research report was generated.")
            print("Please check the pipeline logs for details.")

        feedback = result.get("feedback", "")

        if feedback:
            print("\n" + "-" * 60)
            print("CRITIC FEEDBACK")
            print("-" * 60)
            print(feedback)

    except KeyboardInterrupt:
        print("\n\nResearch interrupted by user.")

    except Exception as exc:
        print(f"\nUnexpected error: {exc}")


if __name__ == "__main__":
    main()
