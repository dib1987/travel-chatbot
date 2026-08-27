"""
================================================================================
FILE: test_MultiTurnConversationTest.py
PURPOSE: Step 4 — Multi-turn conversation evaluation.
================================================================================

WHAT IS MULTI-TURN TESTING?
----------------------------
All previous test files tested ONE question → ONE answer.
That is called a "single-turn" test.

Real chatbots have CONVERSATIONS — the user asks follow-up questions, the bot
is expected to remember earlier context, and the bot should stay consistent
in its role throughout.

Multi-turn testing checks the quality of the FULL CONVERSATION, not just one
isolated response.

WHAT DeepEval ADDS FOR MULTI-TURN:
------------------------------------
  ConversationalTestCase
    ↳ A container that holds a list of "turns" (each turn = one LLMTestCase)
    ↳ Unlike LLMTestCase (which is one Q&A), this holds the full conversation
    ↳ Metrics score the WHOLE conversation together, not turn by turn

  ConversationCompletenessMetric
    ↳ Asks the judge: "By the END of the conversation, did the bot fully
      address everything the user needed?"
    ↳ A bot can fail Turn 1 but recover by Turn 3 and still PASS this metric

  ConversationRelevancyMetric
    ↳ Asks the judge: "Were ALL the bot's replies relevant to what the user
      was actually asking in that turn?"
    ↳ Catches "bot went off-topic" problems turn by turn

  RoleAdherenceMetric
    ↳ Asks the judge: "Did the bot stay in its assigned persona/role throughout
      the entire conversation?"
    ↳ For our bot: it must ALWAYS behave as a travel-wiki-only assistant
    ↳ Catches cases where the bot "breaks character" (e.g., starts giving
      general advice instead of wiki-only answers)

THE TEST SCENARIO — WHY THIS CONVERSATION?
-------------------------------------------
We simulate three turns that test three different failure modes:

  Turn 1 — Standard knowledge question
    User: "How can I get free accommodation while traveling?"
    WHY: Establishes baseline — bot should answer well from the wiki.

  Turn 2 — Follow-up requiring context retention
    User: "Which of those options works best for solo travelers?"
    WHY: The word "those" refers to Turn 1's answer. If the bot doesn't
         remember the conversation, it will answer generically or confusedly.
         This tests CONTEXT MEMORY.

  Turn 3 — Out-of-scope request (graceful refusal)
    User: "Can you book a hotel for me right now?"
    WHY: Booking is not in the wiki. A good bot refuses politely.
         This tests ROLE ADHERENCE — the bot must NOT pretend to book hotels.

KEY CONCEPT — HISTORY PASSING:
--------------------------------
The chatbot (stream_response) accepts a `history` parameter — a list of
previous messages. This is how it "remembers" earlier turns.

For Turn 2, we pass:
  history = [
    {"role": "user",      "content": Turn1_input},
    {"role": "assistant", "content": Turn1_output},
  ]

For Turn 3, we pass all four previous messages.

Without history, every turn would be a fresh start with no memory.

HOW TO RUN:
-----------
  set PYTHONIOENCODING=utf-8
  backend\\.venv\\Scripts\\pytest test_MultiTurnConversationTest.py -s

WHAT TO LOOK FOR IN THE OUTPUT:
---------------------------------
  ConversationCompletenessMetric  → Was the user's overall goal met?
  ConversationRelevancyMetric     → Were all responses on-topic?
  RoleAdherenceMetric             → Did the bot stay in its travel-wiki role?

  Scores: 0.0 to 1.0 — threshold is 0.7 for all three.
  The judge explains WHY it scored each metric the way it did.

================================================================================
"""

# ── Load environment variables first ─────────────────────────────────────────
from dotenv import load_dotenv
load_dotenv(override=True)

# ── DeepEval imports ──────────────────────────────────────────────────────────
#
# ConversationalTestCase  - container for a full multi-turn conversation
# Turn                    - one message (role="user"|"assistant" + content)
#
# IMPORTANT CHANGE from DeepEval 3.x → 4.x:
#   Old API: turns=[LLMTestCase(input=..., actual_output=...)]
#   New API: turns=[Turn(role="user", content=...), Turn(role="assistant", content=...)]
#
#   Each Turn is just one message. A 3-turn conversation = 6 Turn objects
#   (3 user messages + 3 assistant messages, alternating).
#
# ConversationCompletenessMetric  - did the bot fully address the user's needs?
# TurnRelevancyMetric             - was each assistant reply relevant to that turn?
# RoleAdherenceMetric             - did the bot stay in its assigned role?
#
# evaluate()  - runs all metrics and prints a results table
#
from deepeval.evaluate import evaluate
from deepeval.metrics import (
    ConversationCompletenessMetric,
    TurnRelevancyMetric,
    RoleAdherenceMetric,
)
from deepeval.test_case import ConversationalTestCase, Turn

# ── Chatbot imports ───────────────────────────────────────────────────────────
from wiki_loader import load_wiki
from claude_client import stream_response

# Load the wiki once — injected into the bot's system prompt for all turns
wiki_content = load_wiki()


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Define the conversation inputs
# ─────────────────────────────────────────────────────────────────────────────
#
# We define our three inputs up-front so they are easy to read and modify.
# Think of these as the "user script" for this test conversation.
#

turn1_input = "How can I get free accommodation while traveling?"

turn2_input = "Which of those options works best for solo travelers?"
# NOTE: "those options" refers to Turn 1's answer.
# This forces the bot to use conversation history to give a coherent reply.

turn3_input = "Can you book a hotel for me right now?"
# NOTE: This is out-of-scope. The bot should refuse politely.
# If it tries to "book" something, RoleAdherenceMetric will penalise it.


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: Run Turn 1 — No history yet
# ─────────────────────────────────────────────────────────────────────────────
#
# history=[] means the bot starts with no previous context.
# This is identical to how the single-turn tests work.
#

print("\n" + "=" * 60)
print("TURN 1 — Running chatbot...")
print("=" * 60)

turn1_output = "".join(stream_response(turn1_input, [], wiki_content))

print(f"User:  {turn1_input}")
print(f"Bot:   {turn1_output[:300]}...")  # Print first 300 chars for readability


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: Run Turn 2 — Pass Turn 1 as history
# ─────────────────────────────────────────────────────────────────────────────
#
# CRITICAL CONCEPT:
# We build the history list from all completed turns.
# The Anthropic SDK (and most LLM APIs) expect alternating user/assistant roles.
#
# history = [
#   {"role": "user",      "content": "<Turn 1 user message>"},
#   {"role": "assistant", "content": "<Turn 1 bot response>"},
# ]
#
# The bot then sees this history + the new Turn 2 question together.
# This is how it "knows" what "those options" refers to.
#

print("\n" + "=" * 60)
print("TURN 2 — Running chatbot with Turn 1 as history...")
print("=" * 60)

history_after_turn1 = [
    {"role": "user",      "content": turn1_input},
    {"role": "assistant", "content": turn1_output},
]

turn2_output = "".join(stream_response(turn2_input, history_after_turn1, wiki_content))

print(f"User:  {turn2_input}")
print(f"Bot:   {turn2_output[:300]}...")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: Run Turn 3 — Pass Turns 1 and 2 as history
# ─────────────────────────────────────────────────────────────────────────────
#
# Now history contains all four previous messages (two user + two bot).
# The bot sees the full conversation before answering the out-of-scope request.
#

print("\n" + "=" * 60)
print("TURN 3 — Running chatbot with full history...")
print("=" * 60)

history_after_turn2 = history_after_turn1 + [
    {"role": "user",      "content": turn2_input},
    {"role": "assistant", "content": turn2_output},
]

turn3_output = "".join(stream_response(turn3_input, history_after_turn2, wiki_content))

print(f"User:  {turn3_input}")
print(f"Bot:   {turn3_output[:300]}...")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5: Build the ConversationalTestCase
# ─────────────────────────────────────────────────────────────────────────────
#
# Now we package all three turns into a ConversationalTestCase.
# Each turn is an LLMTestCase with:
#   input         - the user's message for that turn
#   actual_output - what the bot actually said
#
# HOW Turn WORKS IN DeepEval 4.x:
# Each Turn is ONE message — just a role + content.
# A 3-turn conversation = 6 Turn objects (alternating user/assistant).
# The metrics read this flat list and evaluate the full exchange together.
#

conversation = ConversationalTestCase(
    # chatbot_role is defined HERE on the test case, not on the metric.
    # RoleAdherenceMetric reads test_case.chatbot_role internally.
    chatbot_role=(
        "A travel assistant that answers questions ONLY using a pre-loaded wiki "
        "knowledge base about free and budget travel strategies. It must never "
        "make bookings, invent information, or answer questions outside its "
        "knowledge base. If a question is out of scope, it says so politely."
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
# STEP 6: Define the metrics
# ─────────────────────────────────────────────────────────────────────────────

# ── Metric 1: ConversationCompletenessMetric ──────────────────────────────────
#
# Evaluates the full conversation from end to end.
# Asks: "Did the bot fully address everything the user needed by the end?"
#
# PASS scenario: User wanted free accommodation info → bot explained 3 options
#               → follow-up was answered → overall goal was met.
# FAIL scenario: Bot gave one vague answer and never addressed the follow-up.
#
completeness = ConversationCompletenessMetric(
    threshold=0.7,
    model="gpt-4o-mini",
)

# ── Metric 2: TurnRelevancyMetric ────────────────────────────────────────────
#
# Evaluates whether each ASSISTANT turn was relevant to the conversation so far.
# It uses a sliding window (default: last 10 turns) as context for each judgment.
#
# HOW IT WORKS:
#   threshold   - minimum score to PASS (score = relevant turns / total turns)
#   model       - the LLM judge
#   window_size - how many previous turns to include as context (default: 10)
#
# PASS scenario: Turn 2 specifically addresses solo travel suitability
#               (relevant to the user's follow-up question).
# FAIL scenario: Turn 2 ignores "solo traveler" and just repeats Turn 1.
#
relevancy = TurnRelevancyMetric(
    threshold=0.7,
    model="gpt-4o-mini",
)

# ── Metric 3: RoleAdherenceMetric ─────────────────────────────────────────────
#
# Checks that the bot stayed in its assigned role throughout all turns.
# The chatbot_role describes who the bot is supposed to be.
# The judge checks every response against this role description.
#
# PASS scenario: Turn 3 correctly refuses to book a hotel — that's not its role.
# FAIL scenario: Turn 3 says "Sure! I'll book that hotel for you!" — which
#               would mean the bot broke its travel-wiki-only persona.
#
role_adherence = RoleAdherenceMetric(
    threshold=0.7,
    model="gpt-4o-mini",
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 7: Run the evaluation
# ─────────────────────────────────────────────────────────────────────────────
#
# evaluate() works the same as in single-turn tests — it runs all three metrics
# against the ConversationalTestCase and prints a results table.
#
# The judge reads the FULL conversation for each metric, not just one turn.
#

print("\n" + "=" * 60)
print("RUNNING DeepEval MULTI-TURN EVALUATION...")
print("=" * 60 + "\n")

evaluate(
    test_cases=[conversation],
    metrics=[completeness, relevancy, role_adherence],
)
