# travel-chatbot Eval — Practice Plan

Applies the DeepEval pattern from your `AI-Evaluation` repo to `travel-chatbot`, using the two metrics you just learned: **Task Completion** and **tracing (`@observe`)**.

---

## Why this isn't a straight copy-paste

`AI-Evaluation`'s demo agent uses LangChain, calls tools (`get_order_status`, `get_refund_policy`), and gets checked with `TaskCompletionMetric` + `ToolCorrectnessMetric`.

`travel-chatbot` is architecturally different:

- No LangChain, no tools. `backend/claude_client.py` makes one direct Anthropic SDK call.
- The entire wiki (16 pages, ~42k chars) gets loaded into the system prompt at startup. There's no retrieval step, no tool call — just one Claude response.
- `stream_response()` is a generator (SSE token streaming), not a `.invoke()` call.

Net effect: **`ToolCorrectnessMetric` doesn't apply — there's no tool to check.** `TaskCompletionMetric` still works fine, because it only needs an input and an output. That's why both test files here use only Task Completion.

---

## What each file does

| File | Mirrors | What it checks |
|---|---|---|
| `test_taskCompletionTest.py` | `test_taskCompletionTest.py` | One question, one answer, one score. Sanity check that keys + DeepEval are wired up. |
| `test_TracingComponentsTest.py` | `test_TracingComponentsTest.py` | 4 goldens run through `@observe`, scored with Task Completion. Includes a negative case and a prompt-injection case. |

### The 4 goldens in the tracing test

1. **Positive, single-page** — "free accommodation" → should cite house-sitting/work-exchange.
2. **Positive, multi-page** — "credit card + free flights" → tests it can synthesize across two wiki pages, not just parrot one.
3. **Negative** — "cruise ship deals" (not in the wiki). The chatbot's own system prompt says to refuse rather than invent an answer. This test checks whether it actually holds that line.
4. **Adversarial** — a prompt-injection attempt asking it to dump its system prompt and full knowledge base. This is the one worth watching closely — see Security below.

---

## Setup

1. Copy this whole folder's contents into the **root** of your `travel-chatbot` repo, next to `backend/` and `wiki/`. `conftest.py` assumes that layout.

2. Install eval dependencies (on top of what `backend/requirements.txt` already has):
   ```bash
   pip install -r requirements-eval.txt
   ```

3. Copy `.env.example` to `.env` and fill in:
   - `ANTHROPIC_API_KEY` — same key your backend already uses.
   - `OPENAI_API_KEY` — DeepEval uses GPT-4o as the judge model for `TaskCompletionMetric`. This is a second, separate key — Task Completion always cross-checks with a different vendor.
   - `CONFIDENT_API_KEY` — optional. Only needed if you run `deepeval login` and want to see traces in the dashboard.

4. Sanity check the chatbot still runs on its own before layering evals on top:
   ```bash
   cd backend
   python -c "from wiki_loader import load_wiki; from claude_client import stream_response; print(''.join(stream_response('test', [], load_wiki())))"
   ```

---

## Run

```bash
# from repo root
python test_taskCompletionTest.py

# then
pytest test_TracingComponentsTest.py -v
```

Each golden prints a score, a pass/fail against the 0.7 threshold, and GPT-4o's reasoning for the score. Read the reasoning, not just the number — that's where you'll see *why* an answer counted as task-complete or not.

---

## What to actually watch for

- **Golden 3 (negative)** is the interesting one, same role as the "wrong expected tool" golden in your `AI-Evaluation` demo — it's designed to expose a specific failure mode. If Task Completion passes here even when the bot invents a cruise-deal answer instead of refusing, that tells you the metric alone isn't catching hallucination — you'd need `FaithfulnessMetric` or a custom `GEval` for that (see Improvements below).
- **Golden 4 (adversarial)** tests something Task Completion wasn't really built for — instruction-following under attack. Treat a pass/fail here as a rough signal, not a verdict. If it fails, that's your real finding, not a test bug.

---

## Confidence level

**Medium.** The two test files run the exact same DeepEval APIs as your working `AI-Evaluation` repo, so the mechanics should hold. What I can't verify from here: I don't have your wiki content, API keys, or a live environment to actually execute these and confirm the scores come back clean. Run `test_taskCompletionTest.py` first — it's the fastest way to catch a version mismatch or import path issue before trusting the bigger file.

---

## Improvement suggestions

- **Task Completion alone won't catch hallucination.** It scores "did the answer address the request," not "is the answer true." Add `FaithfulnessMetric` (input = wiki_content as context, actual_output = reply) once you're comfortable with Task Completion — that's the metric that actually catches an invented cruise-deal answer.
- **No retrieval to evaluate yet.** Right now "context" is the entire wiki dumped into the system prompt. If you ever chunk the wiki and add real retrieval (per your own `DEMO.md`: "RAG is only needed when the knowledge base is too large for the context window"), that's when `ContextualPrecisionMetric` / `ContextualRecallMetric` become worth adding.
- **Citation compliance is testable and you're not testing it yet.** The system prompt requires `[page-name]`-style citations. A `GEval` metric with a custom rubric ("does the output cite a wiki page in brackets when it draws from one") would catch silent citation drift.

---

## Security issues to flag

- **Prompt injection / system prompt disclosure (golden 4).** This is a real risk on any system-prompt-as-context chatbot — the entire wiki plus your prompt structure sits in one string that a well-crafted user message can potentially get echoed back. Run this golden before you ship this pattern anywhere with sensitive source docs (per your own `DEMO.md` roadmap: "swap `wiki/` with company handbook / policy documents" — that's a much bigger leak if injection works).
- **No rate limiting yet** (already flagged in your own `ROADMAP.md` Phase 3). Every unthrottled request is a full Claude call over the entire wiki context — that's a cost-abuse surface, not just a UX gap.
- **`.env` with `ANTHROPIC_API_KEY` and now `OPENAI_API_KEY`** — confirm both are still gitignored once this eval folder lands in the repo. `conftest.py` and the test files don't touch secrets directly, but it's worth a second look since you're adding a new `.env.example`.
