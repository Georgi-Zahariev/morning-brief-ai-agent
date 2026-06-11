import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-sonnet-4-6"
WORDS_PER_MINUTE = 130

SYSTEM_PROMPT = """You write morning audio briefings that are heard, not read.

Rules you never break:
- No bullet points, headers, numbered lists, or markdown of any kind.
- Use natural spoken transitions between topics: "On the AI front...", "Shifting to...", "Meanwhile...", "Closer to home..."
- Vary sentence length deliberately. Short punchy sentences next to longer flowing ones. Never three sentences of the same rhythm in a row.
- State things directly and confidently. Never say "according to", "it was reported", "sources say", or "it has been noted".
- Sound like a smart friend giving you the news over coffee — not a news anchor, not a press release.
- End with exactly one short forward-looking sentence. Not a summary. Something worth thinking about on the commute.
"""


def write(findings: list[dict], config: dict) -> str:
    # 130 wpm is average comfortable listening pace for spoken audio
    commute_minutes = config.get("profile", {}).get("commute_minutes", 10)
    target_words = commute_minutes * WORDS_PER_MINUTE

    briefing_cfg = config.get("briefing", {})
    style = briefing_cfg.get("style", "conversational")
    include_greeting = briefing_cfg.get("greeting", True)
    name = config.get("profile", {}).get("name", "")

    # Build the findings section: each topic gets a header-free block of title + content pairs
    findings_text = ""
    for topic in findings:
        findings_text += f"\n\nTOPIC: {topic['topic']} (priority: {topic['priority']})\n"
        for r in topic.get("results", []):
            findings_text += f"  - {r['title']}: {r['content']}\n"

    greeting_instruction = (
        f"Open with a warm good morning greeting addressed to {name}."
        if include_greeting and name
        else "Open with a warm good morning greeting."
        if include_greeting
        else "Do not include a greeting. Start directly with the first topic."
    )

    user_prompt = f"""Write a morning briefing script for spoken audio.

Target length: {target_words} words (approximately {commute_minutes} minutes at speaking pace).
Style: {style}
{greeting_instruction}

Here are today's research findings:
{findings_text}

Return only the script itself. No preamble, no "here is your briefing", no meta-commentary. Just the words to be spoken."""

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except Exception as e:
        raise RuntimeError(f"Claude API call failed: {e}") from e

    script = next(
        (block.text for block in response.content if block.type == "text"), ""
    ).strip()

    if not script:
        raise RuntimeError("Claude returned an empty response")

    return script
