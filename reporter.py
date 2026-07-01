"""
reporter.py

Takes the raw findings from the evaluator and turns them into a structured risk
report, then writes it to disk as JSON.

The evaluator answers "what is wrong." The reporter answers "how bad is it and
how do I read it at a glance." Splitting these keeps each file doing one job.
"""

import json
import datetime
import config
from evaluator import HALLUCINATION_TYPES

# How much each severity counts toward the numeric risk score.
# A high severity error weighs more than a low one.
SEVERITY_WEIGHTS = {"high": 3, "medium": 2, "low": 1}


def summarize(findings):
    """Roll a list of findings up into counts and an overall risk level."""
    # Start every type at zero so the report always shows the full set of
    # categories, even the ones with no hits. That makes reports comparable.
    counts_by_type = {name: 0 for name in HALLUCINATION_TYPES}
    counts_by_severity = {"high": 0, "medium": 0, "low": 0}
    risk_score = 0

    for f in findings:
        counts_by_type[f["type"]] = counts_by_type.get(f["type"], 0) + 1
        severity = f.get("severity", "low")
        counts_by_severity[severity] = counts_by_severity.get(severity, 0) + 1
        risk_score += SEVERITY_WEIGHTS.get(severity, 1)

    # Risk level reflects the worst single problem found. For an audit narrative
    # one fabricated figure is serious, so we do not average it away.
    if counts_by_severity["high"] > 0:
        risk_level = "HIGH"
    elif counts_by_severity["medium"] > 0:
        risk_level = "MEDIUM"
    elif counts_by_severity["low"] > 0:
        risk_level = "LOW"
    else:
        risk_level = "NONE"

    return {
        "total_hallucinations": len(findings),
        "risk_level": risk_level,
        "risk_score": risk_score,
        "counts_by_type": counts_by_type,
        "counts_by_severity": counts_by_severity,
    }


def build_report(findings):
    """Assemble the full report object, metadata included."""
    return {
        "report_metadata": {
            "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "evaluation_mode": "demo" if config.DEMO_MODE else "live",
            "judge_model": "demo" if config.DEMO_MODE else config.JUDGE_MODEL,
            "source_document": config.GROUND_TRUTH_PATH,
            "narrative_document": config.NARRATIVE_PATH,
        },
        "summary": summarize(findings),
        "hallucinations": findings,
    }


def write_report(report, path=None):
    """Write the report to disk as readable JSON and return where it went."""
    path = path or config.REPORT_PATH
    with open(path, "w") as handle:
        json.dump(report, handle, indent=2)
    return path
