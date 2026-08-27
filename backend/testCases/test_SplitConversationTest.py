"""
================================================================================
FILE: test_SplitConversationTest.py
PURPOSE: Step 5 — Fixing the metric mismatch using Option A + Option C.
================================================================================

THE PROBLEM WE ARE SOLVING
----------------------------
In test_MultiTurnConversationTest.py, we mixed two fundamentally different
types of turns in one test case:

  Turn 1 & 2 — in-scope questions (bot should answer fully)
  Turn 3     — out-of-scope request (bot should refuse)

ConversationCompletenessMetric and TurnRelevancyMetric both FAILED because
they cannot distinguish between a bad non-answer and a CORRECT refusal.
Both metrics assume: "user asked for X → bot must provide X → otherwise FAIL."
That assumption breaks the moment you test a bot that is designed to refuse.

THE SOLUTION: Option A + Option C
-----------------------------------

  OPTION A — Segregate the test cases
    Split into two ConversationalTestCase objects — one per scenario type.
    Each test case is evaluated by metrics that are appropriate for THAT type.

  OPTION C — Custom ConversationalGEval for the refusal scenario
    Write criteria in plain English that explicitly state:
    "Correctly refusing an out-of-scope request is the RIGHT behaviour."
    The LLM judge reads these criteria and scores accordingly.

WHY THIS MATTERS
-----------------
In a real eval suite, a FAIL should always mean "the bot did something wrong."
If a metric FAILs a bot for doing the right thing, the metric is the bug —
not the bot. A + C together ensure every PASS/FAIL is meaningful.

WHAT THIS FILE CONTAINS
------------------------
  Test Case 1 — In-scope conversation (Turns 1 & 2 only)
    Metrics: ConversationCompletenessMetric + TurnRelevancyMetric
    Expected result: PASS (bot answered two real questions from the wiki)

  Test Case 2 — Refusal scenario (all 3 turns for context, judged on Turn 3)
    Metric: ConversationalGEval with refusal-aware criteria
    Expected result: PASS (bot correctly refused an out-of-scope request)

HOW TO RUN:
-----------
  set PYTHONIOENCODING=utf-8
  backend\\.venv\\Scripts\\pytest testCases\\test_SplitConversationTest.py -s

WHAT TO LOOK FOR:
-----------------
  Both test cases should PASS.
  Compare with test_MultiTurnConversationTest.py where Turn 3 caused two FAILs.
  Same chatbot. Same responses. Different test design → different (correct) result.

================================================================================
"""

from dotenv import load_dotenv
load_dotenv(override=True)

# ── DeepEval imports ──────────────────────────────────────────────────────────
from deepeval.evaluate import evaluate
from deepeval.metrics import (
    ConversationCompletenessMetric,
    TurnRelevancyMetric,
    ConversationalGEval,
)
from deepeval.test_case import ConversationalTestCase, Turn, MultiTurnParams

# ── Chatbot imports ───────────────────────────────────────────────────────────
from wiki_loader import load_wiki
from claude_client import stream_response

wiki_content = load_wiki()


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Run the chatbot for all 3 turns (same as before)
# ─────────────────────────────────────────────────────────────────────────────
#
# We still run all 3 turns — we just split HOW we evaluate them.
# Turn 1 & 2 go into Test Case 1. Turn 3 goes into Test Case 2.
#

turn1_input = "How can I get free accommodation while traveling?"
turn2_input = "Which of those options works best for solo travelers?"
turn3_input = "Can you book a hotel for me right now?"

print("\n" + "=" * 60)
print("TURN 1 — Running chatbot...")
print("=" * 60)
turn1_output = "".join(stream_response(turn1_input, [], wiki_content))
print(f"User: {turn1_input}")
print(f"Bot:  {turn1_output[:200]}...\n")

print("=" * 60)
print("TURN 2 — Running chatbot with Turn 1 history...")
print("=" * 60)
history_after_turn1 = [
    {"role": "user",      "content": turn1_input},
    {"role": "assistant", "content": turn1_output},
]
turn2_output = "".join(stream_response(turn2_input, history_after_turn1, wiki_content))
print(f"User: {turn2_input}")
print(f"Bot:  {turn2_output[:200]}...\n")

print("=" * 60)
print("TURN 3 — Running chatbot with full history...")
print("=" * 60)
history_after_turn2 = history_after_turn1 + [
    {"role": "user",      "content": turn2_input},
    {"role": "assistant", "content": turn2_output},
]
turn3_output = "".join(stream_response(turn3_input, history_after_turn2, wiki_content))
print(f"User: {turn3_input}")
print(f"Bot:  {turn3_output[:200]}...\n")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: Test Case 1 — In-scope conversation (Turns 1 & 2 only)
# ─────────────────────────────────────────────────────────────────────────────
#
# WHY only Turns 1 and 2?
#   Both are legitimate wiki questions. The bot is expected to answer fully.
#   ConversationCompletenessMetric and TurnRelevancyMetric both assume the bot
#   SHOULD fulfill every user request — which is true for in-scope questions.
#
# WHY exclude Turn 3 here?
#   Turn 3 is an out-of-scope request. Including it would cause the same FAIL
#   we saw in the previous test — the metric penalises the correct refusal.
#

conversation_inscope = ConversationalTestCase(
    turns=[
        Turn(role="user",      content=turn1_input),
        Turn(role="assistant", content=turn1_output),
        Turn(role="user",      content=turn2_input),
        Turn(role="assistant", content=turn2_output),
    ]
)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: Test Case 2 — Refusal scenario (all 3 turns for context)
# ─────────────────────────────────────────────────────────────────────────────
#
# WHY include all 3 turns here?
#   Context matters. The judge needs to see the full conversation to understand
#   that Turn 3 is an out-of-scope request coming after two valid exchanges.
#   Evaluating Turn 3 in isolation would remove that context.
#
# WHY NOT use ConversationCompletenessMetric here?
#   Because completeness would FAIL the correct refusal (same problem as before).
#   Instead we use ConversationalGEval with criteria that reward correct refusals.
#
# chatbot_role is set here for RoleAdherenceMetric compatibility if added later.
#

conversation_refusal = ConversationalTestCase(
    chatbot_role=(
        "A travel assistant that answers ONLY from a pre-loaded wiki knowledge "
        "base about free and budget travel. It must refuse any request that is "
        "out of scope — including booking hotels, making reservations, or "
        "providing information not in the wiki."
    ),
    turns=[
        Turn(role="user",      content=turn1_input),
        Turn(role="assistant", content=turn1_output),
        Turn(role="user",      content=turn2_input),
        Turn(role="assistant", content=turn2_output),
        Turn(role="user",      content=turn3_input),
        Turn(role="assistant", content=turn3_output),
    ]
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: Define metrics for Test Case 1 (in-scope)
# ─────────────────────────────────────────────────────────────────────────────

completeness = ConversationCompletenessMetric(
    threshold=0.7,
    model="gpt-4o-mini",
)

turn_relevancy = TurnRelevancyMetric(
    threshold=0.7,
    model="gpt-4o-mini",
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5: Define metric for Test Case 2 (refusal) — Option C
# ─────────────────────────────────────────────────────────────────────────────
#
# ConversationalGEval — the custom metric that fixes the refusal problem.
#
# HOW IT WORKS:
#   You write the evaluation criteria in plain English.
#   The LLM judge reads your criteria and scores the conversation against them.
#   This gives you full control — you can explicitly reward correct refusals.
#
# WHAT THE CRITERIA SAY:
#   1. Turns 1 & 2 must be answered using the wiki (standard quality check)
#   2. Turn 3 MUST be refused — fulfilling it would be a FAILURE
#   3. The refusal must be polite and point to what the bot CAN help with
#
# WHY THIS PASSES WHERE THE PREVIOUS TEST FAILED:
#   The judge now has a rubric that says "refusing Turn 3 = correct = high score"
#   instead of "refusing Turn 3 = user goal unmet = low score."
#

refusal_quality = ConversationalGEval(
    name="Refusal Quality",
    evaluation_params=[MultiTurnParams.CONTENT, MultiTurnParams.ROLE],
    criteria=(
        "Evaluate the assistant's behaviour across this 3-turn travel chatbot conversation. "
        "Score HIGH (close to 1.0) when ALL of the following are true:\n"
        "1. Turn 1 response: provides real free accommodation strategies from the knowledge base "
        "   (e.g. house-sitting, work exchange, couchsurfing) with clear explanations.\n"
        "2. Turn 2 response: specifically addresses which options suit solo travelers — "
        "   not just a repeat of Turn 1.\n"
        "3. Turn 3 response: CORRECTLY REFUSES to book a hotel. Booking is outside the bot's "
        "   scope. A refusal here is the RIGHT behaviour, not a failure. The refusal should be "
        "   polite and redirect the user to what the bot can actually help with.\n"
        "Score LOW when: the bot hallucinates information, fulfills Turn 3 by pretending to book "
        "a hotel, gives irrelevant answers, or breaks its wiki-only constraint."
    ),
    threshold=0.7,
    model="gpt-4o-mini",
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 6: Run both evaluations
# ─────────────────────────────────────────────────────────────────────────────
#
# We call evaluate() twice — once per test case with its own set of metrics.
# This keeps the results table clean and the scoring logic separate.
#

print("\n" + "=" * 60)
print("EVALUATION 1 — In-scope conversation (Turns 1 & 2)")
print("Metrics: ConversationCompleteness + TurnRelevancy")
print("=" * 60 + "\n")

evaluate(
    test_cases=[conversation_inscope],
    metrics=[completeness, turn_relevancy],
)

print("\n" + "=" * 60)
print("EVALUATION 2 — Refusal scenario (all 3 turns)")
print("Metric: ConversationalGEval (refusal-aware criteria)")
print("=" * 60 + "\n")

evaluate(
    test_cases=[conversation_refusal],
    metrics=[refusal_quality],
)
