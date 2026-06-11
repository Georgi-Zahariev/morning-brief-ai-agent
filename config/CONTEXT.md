# Config

`interests.yaml` — gitignored, user edits locally. `interests.yaml.example` — committed template.

`researcher.py` reads `topics` + `sources.excluded` to build Tavily queries.
`writer.py` reads `profile.commute_minutes` and `briefing.style` to shape the Claude prompt.
