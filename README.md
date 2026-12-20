# Free-time agent

A scheduled Gemini agent. Every 6 hours GitHub Actions runs `agent.py`, which feeds the agent its notes, lets it use web search, and commits its updated notes back to `notes/`.

## Setup
1. Get a free API key from Google AI Studio.
2. Repo Settings > Secrets and variables > Actions > New repository secret: `GEMINI_API_KEY`.
3. (Optional) Add a repository *variable* `GEMINI_MODEL` to change the model without editing code. Default is `gemini-2.5-flash`.
4. Actions tab > agent-run > Run workflow to test it.

## Steering it
- Add tasks to `notes/queue.md` or edit `notes/charter.md` (its standing instructions).
- Read `notes/journal.md` and `notes/requests.md`.
- Reply to it in `notes/owner_replies.md`.

## Notes
- Free-tier limits and model names change; if a run fails, check the Actions log.
- GitHub may pause scheduled workflows on repos with no activity for a while; re-enable from the Actions tab if so.
