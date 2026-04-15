"""
Wrapper around the Anthropic SDK.
Streams Claude's response token by token.
"""
import os
from typing import Generator
import anthropic

# Free tier uses Haiku (fast + cheap). Swap to claude-sonnet-4-6 for paid tier.
MODEL = "claude-haiku-4-5-20251001"

SYSTEM_TEMPLATE = """\
You are a helpful travel assistant specializing in free and budget travel strategies.

Answer questions ONLY using the knowledge base provided below.
- Give clear, practical answers and cite the specific wiki page(s) you drew from
  (use the page name in brackets, e.g. [work-exchange] or [free-flights]).
- If the answer is NOT in the knowledge base, say clearly:
  "I don't have information about that in my knowledge base."
- Never make up information or draw from general knowledge beyond the wiki.
- Keep answers conversational, friendly, and actionable.

=== KNOWLEDGE BASE ===
{wiki_content}
=== END KNOWLEDGE BASE ===\
"""


def get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY environment variable is not set")
    return anthropic.Anthropic(api_key=api_key)


def stream_response(
    message: str,
    history: list[dict],
    wiki_content: str,
) -> Generator[str, None, None]:
    """
    Stream Claude's reply token by token.
    history is a list of {"role": "user"|"assistant", "content": str} dicts.
    """
    client = get_client()
    system = SYSTEM_TEMPLATE.format(wiki_content=wiki_content)
    messages = history + [{"role": "user", "content": message}]

    with client.messages.stream(
        model=MODEL,
        max_tokens=1024,
        system=system,
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            yield text
