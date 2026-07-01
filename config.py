"""
config.py

One place for every setting. You change things here, not inside the other files.
Keeping settings in one file means someone reading the project can see how it
behaves at a glance, and it means going live later is a one-line change.
"""

import os

# Demo mode runs the whole tool with no API key and no network calls.
# It returns a hardcoded sample evaluation so anyone who clones the repo sees
# real output right away. Set this to False when you want to judge with a live LLM.
DEMO_MODE = True

# The model used as the judge when DEMO_MODE is False.
# Swap this string to try a different OpenAI model.
JUDGE_MODEL = "gpt-4o"

# Temperature 0 tells the model to be as consistent as possible.
# For an evaluation tool you want the same input to give the same verdict.
TEMPERATURE = 0

# The API key is read from an environment variable, never written in the code.
# That keeps secrets out of GitHub. To go live:
#   1. set DEMO_MODE = False above
#   2. run: export OPENAI_API_KEY="your-key-here"
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# Where the tool reads its two inputs and writes its one output.
# Paths are relative to the project root, so the demo works from a fresh clone.
GROUND_TRUTH_PATH = "sample_data/ground_truth.txt"
NARRATIVE_PATH = "sample_data/llm_narrative.txt"
REPORT_PATH = "sample_output/risk_report.json"
