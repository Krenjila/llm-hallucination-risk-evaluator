"""
main.py

The entry point. Run this file and the whole tool runs end to end:
load the two input documents, evaluate the narrative, build the risk report,
write it to disk, and print a short summary to the screen.

    python main.py

Everything it does lives in the other files. main just wires them together and
handles the console output, so the pipeline is easy to read top to bottom.
"""

import config
import evaluator
import reporter


def load_text(path):
    """Read a text file and return its contents."""
    with open(path) as handle:
        return handle.read()


def print_summary(report):
    """Print a short, human-readable version of the report to the console."""
    summary = report["summary"]

    print()
    print("=" * 52)
    print("  LLM HALLUCINATION RISK REPORT")
    print("=" * 52)
    print(f"  Mode:         {report['report_metadata']['evaluation_mode']}")
    print(f"  Risk level:   {summary['risk_level']}")
    print(f"  Risk score:   {summary['risk_score']}")
    print(f"  Total flags:  {summary['total_hallucinations']}")
    print("-" * 52)

    for i, f in enumerate(report["hallucinations"], start=1):
        print(f"  {i}. [{f['severity'].upper()}] {f['type']}")
        print(f"     claim:  {f['narrative_claim']}")
        print(f"     source: {f['source_says']}")
        print()


def main():
    """Run the full pipeline."""
    # In demo mode the evaluator ignores these, but we still load them so the
    # live path and the demo path run through the exact same steps.
    source_text = load_text(config.GROUND_TRUTH_PATH)
    narrative_text = load_text(config.NARRATIVE_PATH)

    findings = evaluator.evaluate(source_text, narrative_text)
    report = reporter.build_report(findings)
    path = reporter.write_report(report)

    print_summary(report)
    print(f"  Full report written to: {path}")
    print()


if __name__ == "__main__":
    main()
