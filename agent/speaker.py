import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

load_dotenv()


def speak(script: str, output_dir: str = "output") -> str:
    api_key = os.environ["ELEVENLABS_API_KEY"]
    voice_id = os.environ["ELEVENLABS_VOICE_ID"]

    # Date-stamped filename keeps one file per run and sorts chronologically
    output_path = Path(output_dir) / f"{date.today().isoformat()}.mp3"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    client = ElevenLabs(api_key=api_key)

    try:
        audio_stream = client.text_to_speech.convert(
            text=script,
            voice_id=voice_id,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
    except Exception as e:
        raise RuntimeError(f"ElevenLabs API call failed: {e}") from e

    # Write chunks as they arrive to avoid buffering the full audio in memory
    try:
        with open(output_path, "wb") as f:
            for chunk in audio_stream:
                if chunk:
                    f.write(chunk)
    except Exception as e:
        raise RuntimeError(f"Failed to write audio file to {output_path}: {e}") from e

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError(f"Audio file was not written or is empty: {output_path}")

    return str(output_path)
