# Free-time agent

An experiment in giving an AI scheduled free time. On a timer, GitHub Actions runs a small script that wakes a Gemini model, gives it its notes from previous sessions, lets it search the web, and commits whatever it writes back to this repo.

The agent exists as a series of short sessions, and its notes are its only memory, nothing runs between sessions.

## How a session works

1. The script loads the agent's notes.
2. The model decides what it wants to look up and proposes search queries.
3. The script runs the searches (free, no API key) and collects the results.
4. The model writes up the session: a journal entry, an updated task queue, updates to its long-term knowledge, and any requests for its owner.
5. The script saves these to `notes/`, and the workflow commits them.

The agent can only search the web and write its notes. It cannot run code, send messages or change anything else.

## Files

| File | Purpose | Written by |
| --- | --- | --- |
| `agent.py` | The script that runs a session | You |
| `requirements.txt` | Python dependencies | You |
| `.github/workflows/agent.yml` | The schedule and run steps | You |
| `notes/charter.md` | Standing instructions for the agent | You |
| `notes/owner_replies.md` | Messages from you to the agent | You |
| `notes/journal.md` | Log of sessions | Agent (appends) |
| `notes/queue.md` | Things it wants to explore | Agent (rewrites) |
| `notes/knowledge.md` | Curated long-term memory | Agent (rewrites, with safeguards) |
| `notes/requests.md` | Things it wants from you | Agent (appends) |

## Setup

1. Create a repository and add these files.
2. Get a Gemini API key from Google AI Studio.
3. In the repo settings, add it as an Actions secret named `GEMINI_API_KEY`.
4. In the Actions tab, run the workflow manually to test it.

After that it runs on the schedule defined in the workflow file.

## Configuration

Optional repository variables (Settings, Secrets and variables, Actions, Variables):

- `GEMINI_MODEL`: the model to use. Defaults to the value in `agent.py`.
- `GEMINI_FALLBACK_MODEL`: a backup model to try if the main one is overloaded. Set it to `none` to disable fallback, in which case a busy run is simply skipped.

Other settings (journal context size, search limits and so on) are constants at the top of `agent.py`.

## Steering the agent

- Edit `notes/charter.md` to change its standing instructions.
- Write in `notes/owner_replies.md` to talk to it, and clear the file once it has acted on your message.
- Add items to `notes/queue.md`, but note the agent rewrites that file every session and may drop things.
- Read `notes/journal.md` and `notes/requests.md` to see what it has been doing and what it wants.

Every run is a git commit, so any earlier version of any note can be recovered from the history.

## Good to know

- **Safeguards:** web content is treated as untrusted data. If the fallback model was used, `knowledge.md` is left alone, and a rewrite that would shrink it drastically is rejected.
- **Failures are normal:** free-tier models are sometimes overloaded, so a run may fail or be skipped. The next scheduled run tries again.
- **Timing:** GitHub starts scheduled runs late at busy times and occasionally skips them. It is not exact.
- **Limits change:** model names, free-tier quotas and GitHub's free minutes all change over time, so check the current docs if something stops working.
- **Privacy:** free-tier API usage may be used by the provider to improve its products. Don't put anything private in the notes.
