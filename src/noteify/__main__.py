from typing import Any, Iterable, TYPE_CHECKING
import json
import multiprocessing as mp
import multiprocessing.connection as mpc
import pathlib
import sys
import tkinter as tk

from faster_whisper.transcribe import Segment

from noteify import gui, trans, kword, summer
from noteify.argparser import parser
from noteify.util import is_wav

if __name__ == "__main__":
    args: dict[str, Any] = vars(parser.parse_args(sys.argv[1:]))
    print(args)
    if not args["infile"].exists():
        print(f"A megadott fájl: {args['infile']} nem elérhető", file=sys.stderr, flush=True)
        sys.exit(1)

    if not is_wav(args["infile"]):
        print("Csak .wav file-ok támogatottak", file=sys.stderr, flush=True)
        sys.exit(1)
    infile = str(args["infile"])

    outfile: str
    if not args["o"]:
        outfile = str(args["infile"].with_suffix(".json"))
    else:
        new_name: str = args["o"].name + ".json"
        outfile = str(args["o"].with_name(new_name))

    do_keywords: bool = not "k" in args["no"]
    do_summary: bool = not "s" in args["no"]

    # GUI és main közötti jelzéshez, adatmozgatáshoz használt FIFO-k
    msgq: mp.Queue = mp.Queue() # GUI irányításához használt FIFO
    repq: mp.Queue = mp.Queue() # GUI-ból való adat visszajuttatás

    # GUI futtatása külön processzban
    gui_p: mp.Process = mp.Process(target=gui.start,
                                   kwargs={"msgq": msgq, "repq": repq})
    gui_p.start()

    # Leiratozás
    msgq.put((1, tk.DISABLED, "Hangfájl feldolgozása...")) # GUI lezár, leiratozó dolgozik
    try:
        segments: Iterable[Segment] = trans.transcribe(infile)
    except:
        # GUI leállítása hiba esetén
        gui_p.terminate()
        gui_p.join()
        raise

    # Leirat részeinek "streamelése" a GUI-nak
    temp: str = ""
    for chunk in segments:
        temp += chunk.text
        msgq.put((0, temp))

    # GUI megnyitása, felhasználói szerkesztésre várás
    msgq.put((1, tk.NORMAL, "Leirat szerkesztése"))
    transcript: str = repq.get()

    # Kulcsszavazás, ha kell
    keywords: list[str] = set()
    if do_keywords:
        msgq.put((1, tk.DISABLED, "Kulcsszavazás..."))
        try:
            keywords = sorted(kword.extract(transcript))
        except:
            gui_p.terminate()
            gui_p.join()
            raise
        temp = ", ".join(keywords)
        # Felhasználó szerkesztés
        msgq.put((0, temp))
        msgq.put((1, tk.NORMAL, "Kulcsszavak szerkesztése"))
        keywords =sorted({kw.strip() for kw in repq.get().split(",")})

    # Összefoglaló készítése, ha kell
    summary: str = ""
    if do_summary:
        msgq.put((1, tk.DISABLED, "Összefoglaló készítése..."))
        try:
            summary: str = summer.summerize(transcript, keywords)
        except:
            gui_p.terminate()
            gui_p.join()
            raise
        # Felhasználó szerkesztés
        msgq.put((0, summary))
        msgq.put((1, tk.NORMAL, "Összefoglaló szerkesztése"))
        summary = repq.get()

    gui_p.terminate()
    gui_p.join()

    # JSON-be mentés
    out: dict[str, Any] = {"transcript": transcript, "keywords": keywords, "summary": summary}

    with open(outfile, "w", encoding="utf-8") as fp:
        json.dump(out, fp)
