"""
Leiratozó  modula noteify programhoz
"""

from typing import Any, Iterable

from faster_whisper import WhisperModel
from faster_whisper.transcribe import Segment

def transcribe(audio: str) -> Iterable["Segment"]:

    """
    Az audio paraméterben átadott hangfájl leiratának szegmenseit adja vissza.
    
    Parameters
    ----------
    audio : str
        A leiratozandó magyar nyelvű hangfájl elérési útja.

    Returns
    -------
    Iterable[Segment]
        Az átirat syegmnseit tartalmazó iterátor.

    """

    opts: dict[str, Any] = {"language": "hu", "beam_size": 1, "without_timestamps": True}

    model: WhisperModel = WhisperModel("turbo", device="cpu", compute_type="int8")

    segments: Iterable["Segment"]
    segments, _ = model.transcribe(audio, **opts)

    return segments
