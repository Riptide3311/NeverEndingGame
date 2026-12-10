# The Never Ending Game

A model-agnostic AI Game Master for Discord. Feed it your lore, plug in any model, gather friends, play.

## Roadmap

1. **Bot skeleton + model layer** ✅ — `/gm` and @mentions answered by any LiteLLM-supported model.
2. **Lore → Obsidian vault** — ingest PDF / .docx / .md into a linked vault (Characters, Places, Factions, Sessions). The vault is the source of truth; SQLite + embeddings is a rebuildable search index.
3. **Heartbeat game loop** — GM answers direct calls immediately, otherwise wakes on a timer to read what happened and decide whether to act. Reads private player channels but can't post there. Knowledge scoping (`known_by` frontmatter) keeps secrets from leaking into public narration.
4. **Playtest + harden** — `/undo`, `/recap`, tone settings, whatever the first real session breaks.

## Setup

1. **Create the Discord bot** at <https://discord.com/developers/applications>: New Application → Bot → copy the token. Under *Privileged Gateway Intents*, enable **Message Content Intent**.
2. **Invite it**: OAuth2 → URL Generator → scopes `bot` + `applications.commands`; permissions *Send Messages*, *Read Message History*, *View Channels*. Open the URL and pick your server.
3. **Install** (Python 3.11+):
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -e ".[dev]"
   cp .env.example .env   # fill in DISCORD_TOKEN, GM_MODEL and the matching API key
   ```
4. **Run**: `neverending` (or `python -m neverending`).

Set `DEV_GUILD_ID` to your server's id while testing so slash commands appear instantly (global sync can take up to an hour).

## Choosing a model

`GM_MODEL` is any [LiteLLM model string](https://docs.litellm.ai/docs/providers). Swap providers by changing one line:

| Provider | `GM_MODEL` | Key |
|---|---|---|
| Anthropic | `anthropic/claude-sonnet-5-5` | `ANTHROPIC_API_KEY` |
| OpenAI | `openai/gpt-5` | `OPENAI_API_KEY` |
| Google | `gemini/gemini-2.5-pro` | `GEMINI_API_KEY` |
| Local | `ollama/llama3.1` | none (`OLLAMA_API_BASE` if not localhost) |

## Commands

- `/gm action:<text>` — speak or act; the GM responds.
- `@GM ...` — same thing via mention.
- `/gm-reset` — clear the GM's memory of this channel.
- `/gm-model` — show which model is running.

Messages that don't call the GM are still observed, so it knows what the table has been doing when you do call it.

## Development

```bash
pytest -q
```
