import sys
from pathlib import Path

import yaml
from dotenv import load_dotenv

from agent import researcher, speaker, writer

load_dotenv()

CONFIG_PATH = Path("config/interests.yaml")


def run(no_audio: bool = False) -> None:
    # Direct the user to the setup step rather than exposing a raw FileNotFoundError
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            "Copy config/interests.yaml.example to config/interests.yaml and fill in your details."
        )

    with open(CONFIG_PATH) as f:
        config = yaml.safe_load(f)

    topics = config.get("topics", [])
    print(f"→ Researching {len(topics)} topics...")
    findings = researcher.research(config)

    word_count = config.get("profile", {}).get("commute_minutes", 10) * 130
    print(f"→ Writing script (~{word_count} words)...")
    script = writer.write(findings, config)

    if no_audio:
        print("\n--- SCRIPT ---\n")
        print(script)
        print("\n--- END SCRIPT ---")
    else:
        print("→ Generating audio...")
        output_path = speaker.speak(script)
        print(f"✓ Saved to {output_path}")


if __name__ == "__main__":
    no_audio = "--no-audio" in sys.argv
    try:
        run(no_audio=no_audio)
    except (RuntimeError, FileNotFoundError) as e:
        print(f"Error: {e}")
        # Exit with code 1 so cron and other callers can detect failure
        sys.exit(1)
