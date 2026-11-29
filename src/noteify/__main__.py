from typing import Any, Iterable, TYPE_CHECKING
import json
import multiprocessing as mp
import multiprocessing.connection as mpc
import pathlib
import sys
import os

import faster_whisper as fw
import ollama

from noteify import gui, trans, kword, summer, config
from noteify.gui import MsgType
from noteify.argparser import parser
from noteify.util import is_wav
from noteify import config

if __name__ == "__main__":
    args: dict[str, Any] = vars(parser.parse_args(sys.argv[1:]))
    if not args["infile"].exists():
        print(f"A megadott fájl: {args['infile']} nem elérhető", file=sys.stderr, flush=True)
        sys.exit(1)

    infile = str(args["infile"])

    outfile: str
    if not args["o"]:
        outfile = str(args["infile"].with_suffix(".json"))
    else:
        new_name: str = args["o"].name + ".json"
        outfile = str(args["o"].with_name(new_name))

    os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1" # HF figyelmeztető üzenet kikapcsolása
    try:
        trans.load_model() # Whisper model betöltése, egyben lokális elérhetőségének ellenőrzése
    except FileNotFoundError:
        ans: str
        while True:
            ans = input("A leiratozó modell nem áll helyben rendelkezésre. "\
                        "Le akarja tölteni? [i/n]").lower()
            if ans in ["i","n"]:
                break
        if ans == "i":
            print("Leiratozó modell letöltése, ez eltarthat egy kis ideig...")
            fw.utils.download_model(config.trans_model)
            trans.load_model()
        else:
            sys.exit(1)

    ollama_avail: set[str] = {m.model for m in ollama.list().models}
    if config.kw_model not in ollama_avail: # Kulcsszavazó lokálisan elérhető?
        while True:
            ans = input("A kulcsszavazó modell nem áll helyben rendelkezésre. "\
                        "Le akarja tölteni? [i/n]").lower()
            if ans in ["i","n"]:
                break
        if ans == "i":
            print("Kulcsszavazó modell letöltése, ez eltarthat egy kis ideig...")
            ollama.pull(config.kw_model)
        else:
            sys.exit(1)
    if config.sum_model not in ollama_avail: # Összefoglaló lokálisan elérhető?
        while True:
            ans = input("Az összefoglaló modell nem áll helyben rendelkezésre. "\
                        "Le akarja tölteni? [i/n]").lower()
            if ans in ["i","n"]:
                break
        if ans == "i":
            print("Összefoglaló modell letöltése, ez eltarthat egy kis ideig...")
            ollama.pull(config.sum_model)
        else:
            sys.exit(1)

    # GUI és main közötti jelzéshez, adatmozgatáshoz használt FIFO-k
    msgq: mp.Queue = mp.Queue() # GUI irányításához használt FIFO
    repq: mp.Queue = mp.Queue() # GUI-ból való adat visszajuttatás

    # GUI futtatása külön processzban
    gui_p: mp.Process = mp.Process(target=gui.start,
                                   kwargs={"msgq": msgq, "repq": repq})
    gui_p.start()

    # Leiratozás
    try:
        segments: Iterable[fw.transcribe.Segment] = trans.transcribe(infile)
    except:
        # GUI leállítása hiba esetén
        gui_p.terminate()
        gui_p.join()
        raise

    # Leirat részeinek "streamelése" a GUI-nak
    temp: str = ""
    for chunk in segments:
        temp += chunk.text
        msgq.put((MsgType.PRINT, temp))

    msgq.put((MsgType.UNLOCK, )) # GUI felnyitása
    transcript: str = repq.get() # Felhasználói szerkesztésre várás

    # Kulcsszavazás
    keywords: list[str] = set()
    try:
        kw_str = kword.extract(transcript)
    except:
        gui_p.terminate()
        gui_p.join()
        raise
    # Felhasználó szerkesztés
    msgq.put((MsgType.PRINT, kw_str))
    msgq.put((MsgType.UNLOCK, ))
    keywords = sorted({kw.strip() for kw in repq.get().split(",")})

    # Összefoglaló készítése
    summary: str = ""
    try:
        resp_stream = summer.summerize(transcript, keywords)
    except:
        gui_p.terminate()
        gui_p.join()
        raise
    # Válasz streamelsése a GUI-nak
    temp = ""
    for chunk in resp_stream:
        temp += chunk.message.content
        msgq.put((MsgType.PRINT, temp))
    msgq.put((MsgType.UNLOCK,))
    # Felhasználó szerkesztés
    summary = repq.get()

    gui_p.terminate()
    gui_p.join()

    # JSON-be mentés
    out: dict[str, Any] = {"transcript": transcript, "keywords": keywords, "summary": summary}

    with open(outfile, "w", encoding="utf-8") as fp:
        json.dump(out, fp)
