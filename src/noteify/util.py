"""
Kisegítő funkciók a noteifz programhoz
"""

import os

def is_wav(infile: os.PathLike) -> bool:

    """
    Megvizsgalja, hogy egy adott fajl valoban wav formatumu-e
    """

    with open(infile, 'rb') as f:
        header = f.read(12)

    if len(header) < 12:
        return False

    riff = header[0:4] == b'RIFF'
    wave = header[8:12] == b'WAVE'

    return riff and wave
