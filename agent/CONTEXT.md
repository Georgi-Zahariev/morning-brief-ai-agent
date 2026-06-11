# Agent

## Modules
| Module | Input | Output |
|---|---|---|
| `researcher.py` | config dict | `list[{"topic", "priority", "results": [{"title","url","content"}]}]` |
| `writer.py` | findings list + config dict | plain string script (spoken audio) |
| `speaker.py` | script string + output_dir | string path to saved MP3 |

## Rules
- `main.py` is the only orchestrator — modules never import each other
- Each module raises `RuntimeError` with a clear message on failure
- `main.py` catches and exits with code 1 — no tracebacks shown to user
