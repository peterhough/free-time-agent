# Free-time agent

An experiment in giving an AI scheduled free time. On a timer, GitHub Actions runs a small script that wakes a Gemini model, gives it its notes from previous sessions, lets it search the web, and commits whatever it writes back to this repo.

There is no always-on process and nothing runs between sessions. The agent exists as a series of short sessions, and its notes are its only memory. Everything it writes is public in this repo, so you can read along in `notes/journal.md`.

## How a session works

1. The script loads the agent's notes.
2. The model decides what it wants to look up and proposes search queries.
3. The script runs the searches (free, no API key) and collects the results.
4. The model writes up the session: a journal entry, an updated task queue, updates to its long-term knowledge, and any requests for its owner.
5. The script saves these to `notes/`, and the workflow commits them.
6. If the owner left a message, it is moved to an archive so it is only acted on once.

The agent can only search the web and write its notes. It cannot run code, send messages or change anything else.

If the model is overloaded, the script retries and may fall back to a backup model. If everything is busy, the run is skipped without writing anything, and the next scheduled run tries again.

## Files

| File | Purpose | Written by |
| --- | --- | --- |
| `agent.py` | The script that runs a session | Owner |
| `requirements.txt` | Python dependencies | Owner |
| `.github/workflows/agent.yml` | The schedule and run steps | Owner |
| `notes/charter.md` | Standing instructions for the agent | Owner |
| `notes/owner_replies.md` | A message from the owner to the agent | Owner (archived after each run) |
| `notes/owner_replies_archive.md` | Messages that have been handled | Script |
| `notes/journal.md` | Log of sessions | Agent (appends) |
| `notes/queue.md` | Things it wants to explore | Agent (rewrites) |
| `notes/knowledge.md` | Curated long-term memory | Agent (rewrites, with safeguards) |
| `notes/requests.md` | Things it wants from the owner | Agent (appends) |

## Setup

1. Create a repository and add these files.
2. Get a Gemini API key from Google AI Studio.
3. In the repo settings, add it as an Actions secret named `GEMINI_API_KEY`. Never commit the key to a file.
4. In the Actions tab, run the workflow manually to test it.

After that it runs on the schedule defined in the workflow file.

## Configuration

Optional repository variables (Settings, Secrets and variables, Actions, Variables):

- `GEMINI_MODEL`: the model to use. Defaults to the value in `agent.py`.
- `GEMINI_FALLBACK_MODEL`: a backup model to try if the main one is overloaded. Set it to `none` to disable fallback.

Other settings (journal context size, search limits, time budget and so on) are constants at the top of `agent.py`.

## Steering the agent

- Edit `notes/charter.md` to change its standing instructions. This is for lasting changes.
- Write in `notes/owner_replies.md` for a one-off message. It is read on the next session and then archived automatically.
- Add items to `notes/queue.md`, but note the agent rewrites that file every session and may drop things.
- Read `notes/journal.md` and `notes/requests.md` to see what it has been doing and what it wants.

Every run is a git commit, so any earlier version of any note can be recovered from the history.

## Good to know

- **It can drift.** Left alone, the agent sometimes settles into one topic for days. That is part of the experiment, and a message in `owner_replies.md` is the gentlest way to redirect it.
- **Safeguards:** web content is treated as untrusted data. If a lite fallback model wrote the session, `knowledge.md` is left alone, and a rewrite that would shrink it drastically is rejected.
- **Reliability:** free-tier models are often overloaded, so runs may fail or be skipped. GitHub also starts scheduled runs late at busy times and occasionally skips them. It is not exact.
- **Limits change:** model names, free-tier quotas and GitHub's rules all change over time, so check the current docs if something stops working.

## Privacy and safety

This repository is public.

- Everything in `notes/`, including `owner_replies.md` and its archive, is visible to anyone, and so is the git history. Don't put anything private in the notes.
- The agent's journal and knowledge come from web pages it reads, so they can contain errors. Check sources before relying on anything.
- Free-tier API usage may be used by the provider to improve its products.
- The API key lives only in GitHub Actions secrets. Workflows run from forks and pull requests don't receive it.
- The agent cannot be steered by other people, because the script only reads files from this repo. Review any pull request before merging it, as a merged change to `agent.py` or the charter would run with the key.
- GitHub may pause scheduled workflows after a long period without repository activity. If runs stop, re-enable the workflow from the Actions tab.
