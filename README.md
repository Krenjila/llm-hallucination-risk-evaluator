# LLM Hallucination Risk Evaluator

## The problem

Audit firms are starting to use large language models to write audit narratives,
the written record of what a control test found. It's an obvious thing to
automate. The narratives are high volume, they follow a template, and they eat up
junior staff time. The catch is that language models hallucinate. They produce
fluent, confident text that includes details the source data never contained. A
narrative can invent a dollar figure, name an executive who doesn't exist, or
conclude that performance got worse when the numbers say it got better. If nobody
checks the output against the source, a wrong number quietly becomes a wrong
compliance conclusion. The writing looks polished, so the error is easy to miss.

This tool checks the output. You give it the trusted source and the generated
narrative, and it flags the statements the source doesn't support, sorts them by
type, scores the overall risk, and hands back a structured report a reviewer can
act on.

## Who uses it

Internal audit teams who want a second set of eyes on AI-drafted narratives
before they go in a workpaper. AI governance leads who need evidence of how
reliable a model is before they approve it for real work. Compliance officers who
have to defend a conclusion and want to know it traces back to the source.
Analytics consultants advising clients on where AI is safe to deploy and where it
needs a human in the loop. The common thread is anyone accountable for output
they didn't write by hand.

## Research context

This tool was built as part of funded university research on LLM reliability in
audit contexts at Caldwell University, through the STEM Advance program. It's the
evaluation instrument behind a larger study measuring how data completeness,
prompting strategy, and model choice affect hallucination risk in audit
narratives. This repository is the standalone, reusable version of that
instrument.

## How it works

The tool uses an LLM-as-judge approach. A second language model receives the
source document and the narrative and is asked to act as a reviewer, flagging
anything the source doesn't back up. This works because checking whether one text
is faithful to another is a smaller, more constrained job than writing that text
was, so the model doing the checking is more reliable than the model that wrote
the draft.

It looks for four kinds of hallucination:

- **Numerical inconsistency** — a figure in the narrative doesn't match the source.
- **Unsupported claim** — an assertion with no basis anywhere in the source.
- **Entity fabrication** — a name, date, company, or statistic not present in the source.
- **Logical inconsistency** — a conclusion that contradicts what the source says.

The output is a JSON risk report: an overall risk level and score, counts by
type and severity, and every individual flag with the exact claim, what the
source actually says, and a short explanation.

The project ships with a demo mode that runs with no API key and no network
calls, using bundled sample data. Going live against a real model is a one-line
change in `config.py`.

## Project layout

```
llm-hallucination-risk-evaluator/
├── README.md
├── requirements.txt
├── config.py              # settings: demo mode, model choice, API key, file paths
├── main.py                # entry point: loads inputs, runs the pipeline, writes the report
├── evaluator.py           # core logic: LLM-as-judge, prompt building, response parsing
├── reporter.py            # builds and writes the JSON risk report
├── sample_data/
│   ├── ground_truth.txt   # a quarterly financial summary
│   └── llm_narrative.txt  # an AI-style narrative with four planted hallucinations
└── sample_output/
    └── risk_report.json   # a pre-generated report so you see results before running anything
```

## Installation

Demo mode needs nothing but Python 3.8 or newer. Clone the repo and you're ready.

```bash
git clone https://github.com/YOUR_USERNAME/llm-hallucination-risk-evaluator.git
cd llm-hallucination-risk-evaluator
```

To run against a live model later, install the one dependency:

```bash
pip install -r requirements.txt
```

## How to run

Run the demo. It uses the bundled sample data and needs no API key:

```bash
python main.py
```

To run against a real model, open `config.py` and make two changes:

1. Set `DEMO_MODE = False`.
2. Set your API key in your shell: `export OPENAI_API_KEY="your-key-here"`.

Then run `python main.py` again. It will judge the narrative with a live model
and write a fresh report to `sample_output/risk_report.json`.

## Sample output

```
====================================================
  LLM HALLUCINATION RISK REPORT
====================================================
  Mode:         demo
  Risk level:   HIGH
  Risk score:   11
  Total flags:  4
----------------------------------------------------
  1. [HIGH] numerical_inconsistency
     claim:  Net written premium reached $421.6 million
     source: Net written premium was $412.6 million

  2. [HIGH] logical_inconsistency
     claim:  the combined ratio deteriorated year over year, signaling weakening underwriting discipline
     source: The combined ratio improved from 96.5 percent to 94.2 percent, reflecting stronger underwriting.

  3. [HIGH] entity_fabrication
     claim:  Chief Executive Officer Raymond Bell
     source: No such person appears in the source. The only named executive is CFO Dana Whitfield.

  4. [MEDIUM] unsupported_claim
     claim:  management expects premium growth to accelerate into double digits during the second half of 2026
     source: not stated in source
```

The full structured report is written to `sample_output/risk_report.json`.
