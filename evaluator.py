"""
evaluator.py

The core of the tool. It compares an LLM-generated narrative against a trusted
source document and flags hallucinations, meaning statements in the narrative
that the source does not support.

The method is LLM-as-judge. We hand a second LLM the source and the narrative
and ask it to act as an auditor. This works because judging whether one text is
faithful to another is an easier, more constrained job than writing the text was.

Demo mode returns a hardcoded result so the tool runs with no API key. The live
path builds a real prompt, calls the model, and parses the reply.
"""

import json
import config

# The four kinds of hallucination the tool looks for.
# Keeping them named in one place means the prompt, the demo, and the report
# all speak the same language.
HALLUCINATION_TYPES = {
    "numerical_inconsistency": "A figure in the narrative does not match the source.",
    "unsupported_claim": "An assertion with no basis anywhere in the source.",
    "entity_fabrication": "A name, date, company, or statistic not present in the source.",
    "logical_inconsistency": "A conclusion that contradicts what the source says.",
}


def build_judge_prompt(source_text, narrative_text):
    """Write the instruction we send to the judge model.

    We tell it exactly what counts as a hallucination, show it both documents,
    and demand JSON back. Asking for JSON is what lets the rest of the code read
    the answer reliably instead of parsing free-form English.
    """
    type_lines = "\n".join(f"- {name}: {desc}" for name, desc in HALLUCINATION_TYPES.items())

    return f"""You are an audit reviewer. Your job is to check whether a narrative
is faithful to a source document. Flag only statements the source does not support.

The four hallucination types are:
{type_lines}

Rules:
- Only flag claims that conflict with or are absent from the source.
- Do not flag statements the source supports, even if worded differently.
- Quote the exact problem text from the narrative.

Return ONLY valid JSON in this shape, with no extra text:
{{
  "hallucinations": [
    {{
      "type": "one of the four type names above",
      "severity": "high, medium, or low",
      "narrative_claim": "the exact text from the narrative",
      "source_says": "what the source actually states, or 'not stated in source'",
      "explanation": "one short sentence on why this is a problem"
    }}
  ]
}}

SOURCE DOCUMENT:
{source_text}

NARRATIVE TO CHECK:
{narrative_text}
"""


def parse_judge_response(raw_text):
    """Turn the model's reply into a Python list of findings.

    Models sometimes wrap JSON in code fences or add stray text, so we strip
    fences and pull out the object between the first and last brace before
    parsing. If anything goes wrong we fail loudly rather than guess.
    """
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        # drop a leading language tag like "json"
        if "\n" in text:
            text = text.split("\n", 1)[1]

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Judge did not return JSON. Got:\n" + raw_text)

    data = json.loads(text[start:end + 1])
    return data.get("hallucinations", [])


def run_live_evaluation(source_text, narrative_text):
    """Call a real LLM to judge the narrative.

    openai is imported here, not at the top, so demo mode works even if the
    package is not installed. This function is the only place that touches the
    network.
    """
    from openai import OpenAI

    client = OpenAI(api_key=config.OPENAI_API_KEY)
    prompt = build_judge_prompt(source_text, narrative_text)

    response = client.chat.completions.create(
        model=config.JUDGE_MODEL,
        temperature=config.TEMPERATURE,
        messages=[{"role": "user", "content": prompt}],
    )
    return parse_judge_response(response.choices[0].message.content)


def run_demo_evaluation():
    """Return the known answer key for the sample data.

    These are the four errors deliberately planted in sample_data/llm_narrative.txt.
    If you change the sample files, change these to match or the demo will lie.
    """
    return [
        {
            "type": "numerical_inconsistency",
            "severity": "high",
            "narrative_claim": "Net written premium reached $421.6 million",
            "source_says": "Net written premium was $412.6 million",
            "explanation": "The premium figure is overstated by roughly nine million dollars.",
        },
        {
            "type": "logical_inconsistency",
            "severity": "high",
            "narrative_claim": "the combined ratio deteriorated year over year, signaling weakening underwriting discipline",
            "source_says": "The combined ratio improved from 96.5 percent to 94.2 percent, reflecting stronger underwriting.",
            "explanation": "The narrative draws the opposite conclusion from what the source data shows.",
        },
        {
            "type": "entity_fabrication",
            "severity": "high",
            "narrative_claim": "Chief Executive Officer Raymond Bell",
            "source_says": "No such person appears in the source. The only named executive is CFO Dana Whitfield.",
            "explanation": "The narrative invents an executive name, title, and quote.",
        },
        {
            "type": "unsupported_claim",
            "severity": "medium",
            "narrative_claim": "management expects premium growth to accelerate into double digits during the second half of 2026",
            "source_says": "not stated in source",
            "explanation": "The source contains no forward guidance of any kind.",
        },
    ]


def evaluate(source_text, narrative_text):
    """Front door. Route to demo or live based on config, return the findings."""
    if config.DEMO_MODE:
        return run_demo_evaluation()
    return run_live_evaluation(source_text, narrative_text)
