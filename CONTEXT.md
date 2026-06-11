# Morning Brief

Personal AI agent: researches topics → writes spoken script → produces MP3 via ElevenLabs. Runs daily via cron.

## Stack
Python 3.11+ | Tavily (search) | Anthropic Claude (write) | ElevenLabs (TTS)

## Pipeline
`main.py` → `researcher.py` → `writer.py` → `speaker.py` → `output/YYYY-MM-DD.mp3`

## Key files
| File | Purpose |
|---|---|
| `config/interests.yaml` | Personal config (gitignored) |
| `config/interests.yaml.example` | Committed template |
| `agent/researcher.py` | Tavily searches → structured findings |
| `agent/writer.py` | Claude → spoken-word script |
| `agent/speaker.py` | ElevenLabs → MP3 |
| `.env` | API keys (gitignored) |

## Design
- No scaling — runs once a day, keep it simple
- Personal config and keys stay out of git
- Each module is independently testable
- Prompts live in the module that uses them
