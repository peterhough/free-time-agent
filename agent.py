"""Scheduled 'free time' agent: reads its notes, thinks, writes new notes."""
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from google import genai
from google.genai import types

MODEL = os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash"
NOTES = Path("notes")
MAX_JOURNAL_CONTEXT = 6000   # chars of recent journal fed back in
MAX_QUEUE_CHARS = 4000
MAX_ENTRY_CHARS = 5000


def read(name):
    p = NOTES / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def append(name, text):
    with (NOTES / name).open("a", encoding="utf-8") as f:
        f.write(text)


def parse_sections(text):
    pattern = re.compile(r"^=== (JOURNAL|QUEUE|REQUESTS) ===\s*$", re.M)
    matches = list(pattern.finditer(text))
    parts = {}
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts[m.group(1)] = text[m.end():end].strip()
    return parts


def main():
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY is not set")
    NOTES.mkdir(exist_ok=True)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    charter = read("charter.md")
    queue = read("queue.md") or "(empty)"
    journal = read("journal.md")[-MAX_JOURNAL_CONTEXT:] or "(no entries yet)"
    replies = read("owner_replies.md") or "(none)"

    prompt = f"""Current time: {now}

## Your task queue (notes/queue.md)
{queue}

## Recent journal (newest last)
{journal}

## Replies from your owner (notes/owner_replies.md)
{replies}

It is your scheduled session. Work on the top item in your queue, or follow your own curiosity if the queue is empty. You may use web search.

Reply using EXACTLY these three sections, each starting with its marker line:

=== JOURNAL ===
What you did and found this session, with sources. Concise (under 400 words).

=== QUEUE ===
Your full updated task queue as a markdown list (replace the old one). Include new ideas you want to explore.

=== REQUESTS ===
Anything you would like to ask your owner for or tell them. Write "none" if nothing.
"""

    client = genai.Client()  # reads GEMINI_API_KEY
    resp = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=charter,
            tools=(
                [types.Tool(google_search=types.GoogleSearch())]
                if os.environ.get("USE_SEARCH") == "1"
                else None
            ),
        ),
    )
    text = (resp.text or "").strip()
    if not text:
        sys.exit("Empty response from model; nothing written")

    parts = parse_sections(text)
    entry = parts.get("JOURNAL") or text  # fall back to raw text
    append("journal.md", f"\n## {now}\n{entry[:MAX_ENTRY_CHARS]}\n")

    new_queue = parts.get("QUEUE")
    if new_queue:
        (NOTES / "queue.md").write_text(new_queue[:MAX_QUEUE_CHARS] + "\n", encoding="utf-8")

    req = parts.get("REQUESTS", "")
    if req and not req.lower().startswith("none"):
        append("requests.md", f"\n## {now}\n{req[:MAX_ENTRY_CHARS]}\n")

    print(f"Run complete with {MODEL}")


if __name__ == "__main__":
    main()
