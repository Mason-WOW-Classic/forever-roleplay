"""Play the bundled completion effect without changing volume or blocking UI."""
from pathlib import Path

COMPLETION_SOUND = Path(__file__).resolve().parent / "assets" / "complete.wav"


def play_completion() -> None:
    if not COMPLETION_SOUND.is_file():
        raise OSError("Completion sound is missing")
    try:
        import winsound
    except ImportError:
        raise OSError("Windows sound playback is unavailable") from None
    winsound.PlaySound(str(COMPLETION_SOUND),
                       winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
