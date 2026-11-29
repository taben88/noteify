"""
Leiratozó  modula noteify programhoz
"""

from typing import Any, Iterable
import os

from faster_whisper import WhisperModel
from faster_whisper.transcribe import Segment
from huggingface_hub.errors import LocalEntryNotFoundError

from noteify import config

model: WhisperModel|None = None

def load_model() -> None:
    global model
    if model is None:
        try:
            model = WhisperModel(config.trans_model,
                                 device="cpu",
                                 compute_type="int8",
                                 cpu_threads=os.cpu_count() or 4,
                                 local_files_only=True)
        except LocalEntryNotFoundError:
            raise FileNotFoundError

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
        Az átirat szegmenseit tartalmazó iterátor.
    """

    global model

    opts: dict[str, Any] = {"language": "hu",
                            "beam_size": 2,
                            "without_timestamps": True,
                            "condition_on_previous_text": False,
                            }

    segments: Iterable["Segment"]
    segments, _ = model.transcribe(audio, **opts)

    return segments
