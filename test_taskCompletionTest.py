"""
================================================================================
FILE: test_taskCompletionTest.py
PURPOSE: Step 1 — The simplest possible AI evaluation test.
         One question → one answer → one score.
================================================================================

WHAT IS AI EVALUATION?
-----------------------
When you build a chatbot or AI agent, you need a way to check whether it is
actually giving good answers. AI evaluation (or "LLM eval") is the process of
automatically scoring your AI's responses using another AI as the judge.

Think of it like this:
  - Your chatbot  = the student
  - DeepEval      = the exam system
  - GPT-4o-mini   = the teacher grading the exam
  - The metric    = the grading rubric

WHAT THIS FILE TEACHES:
------------------------
This is the starting point. It contains exactly three things:
  1. A user question (the input)
  2. The chatbot's real answer (the actual_output)
  3. A metric that scores how good the answer is

Run this file FIRST to confirm your API keys work and DeepEval is wired up.

HOW TO RUN:
-----------
In your Command Prompt (from the project root):
  set PYTHONIOENCODING=utf-8
  backend\.venv\Scripts\pytest test_taskCompletionTest.py -s

WHAT TO LOOK FOR IN THE OUTPUT:
--------------------------------
  Score: 0.0 - 1.0   (higher is better)
  Threshold: 0.7      (score must be >= 0.7 to pass)
  Status: PASSED ✅ or FAILED ❌
  Reason: The judge explains WHY it gave that score

================================================================================
"""

# ── STEP 1: Load environment variables ───────────────────────────────────────
#
# Our API keys (ANTHROPIC_API_KEY, OPENAI_API_KEY) are stored in a .env file.
# load_dotenv() reads that file and puts the keys into the environment so the
# Anthropic and OpenAI SDKs can find them automatically.
#
# override=True means: if the same key already exists as a Windows environment
# variable, the .env file wins. This prevents stale keys from causing errors.
#
from dotenv import load_dotenv
load_dotenv(override=True)

# ── STEP 2: Import DeepEval components ───────────────────────────────────────
#
# evaluate()             - runs the scoring and prints a results table
# TaskCompletionMetric   - the metric (grading rubric) we will use
# LLMTestCase            - a container that holds one input + one output
#
from deepeval.evaluate import evaluate
from deepeval.metrics import TaskCompletionMetric
from deepeval.test_case import LLMTestCase

# ── STEP 3: Import our chatbot ────────────────────────────────────────────────
#
# load_wiki()      - reads all wiki markdown pages into one big string
# stream_response() - sends a message to Claude and streams back the reply
#
# conftest.py (in the project root) adds backend/ to sys.path so these
# imports work when running via pytest.
#
from wiki_loader import load_wiki
from claude_client import stream_response


# ── STEP 4: Load the knowledge base ──────────────────────────────────────────
#
# The wiki is 15+ markdown pages about budget travel strategies.
# It gets injected into Claude's system prompt so it can answer questions
# ONLY from that knowledge — it cannot use outside knowledge.
#
wiki_content = load_wiki()


# ── STEP 5: Define the test input ────────────────────────────────────────────
#
# This is the question we are testing the chatbot with.
# A good eval covers multiple types of questions — see test_TracingComponentsTest.py
# for a more complete multi-scenario test.
#
user_input = "How can I get free accommodation while traveling?"


# ── STEP 6: Get the chatbot's actual response ─────────────────────────────────
#
# stream_response() is a generator — it yields tokens one at a time (like
# typing animation in a chat app). We join all tokens into one complete string
# so DeepEval can score the full answer.
#
actual_output = "".join(stream_response(user_input, [], wiki_content))

# Print the response so you can read it before seeing the score.
print("\n" + "=" * 60)
print("CHATBOT RESPONSE:")
print("=" * 60)
print(actual_output)
print("=" * 60 + "\n")


# ── STEP 7: Create a test case ────────────────────────────────────────────────
#
# LLMTestCase is a simple container. At minimum it needs:
#   input         - the question that was asked
#   actual_output - what the chatbot actually said
#
# Some metrics also need:
#   expected_output    - what a perfect answer would look like
#   retrieval_context  - what sources the bot had access to
# (We will use those in the more advanced test files.)
#
test_case = LLMTestCase(
    input=user_input,
    actual_output=actual_output,
)


# ── STEP 8: Define the metric ─────────────────────────────────────────────────
#
# TaskCompletionMetric asks GPT-4o-mini:
#   "Given the user's input, did this output actually complete the task?"
#
# Parameters:
#   threshold - minimum score to PASS (0.0 to 1.0). 0.7 means 70%.
#   model     - the AI judge. gpt-4o-mini is cheaper + faster, still accurate.
#
# IMPORTANT LIMITATION of this metric:
#   It takes the user's request literally as "the task to complete."
#   This means it will FAIL a correct refusal (e.g. "I don't know about cruises")
#   because it sees the user's goal as unfulfilled.
#   → For negative/adversarial scenarios, use AnswerRelevancyMetric instead.
#   → See test_MultiMetricsTest.py for a comparison of all metrics.
#
metric = TaskCompletionMetric(threshold=0.7, model="gpt-4o-mini")


# ── STEP 9: Run the evaluation ────────────────────────────────────────────────
#
# evaluate() sends the test case to the metric, gets a score from the LLM judge,
# prints a results table, and pushes results to the Confident AI dashboard
# (if CONFIDENT_API_KEY is set in your .env).
#
evaluate(
    test_cases=[test_case],
    metrics=[metric],
)
