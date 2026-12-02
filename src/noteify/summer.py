"""
Összefoglaló modul a noteify programhoz

Helyi LLM-et (Ollama) használ arra, hogy a leiratból címmel ellátott, tömör jegyzetet
készítsen. Ha kulcsszavak is érkeznek, a modell ezek alapján súlyozza, hogy a bemenet
mely részeire koncentráljon.

Önállóan is futtatható (a modell külön bemutatásához):
    python -m noteify.summer leirat.txt -k "kulcsszó1, kulcsszó2" -m gemma3:4b

Előfeltétel: futó Ollama szerver (https://ollama.com) és letöltött modell, pl.:
    ollama pull gemma3:4b
"""

from typing import Collection
import argparse
import json
import sys

import ollama

from noteify import config

SYSTEM_PROMPT: str = """\
Te egy jegyzetkészítő asszisztens vagy. Egy magyar nyelvű hangfelvétel leiratát kapod, \
amely beszédfelismerővel készült, ezért elírásokat, ismétléseket és töltelékszavakat \
tartalmazhat.

A feladatod:
1. Adj a jegyzetnek rövid címet (legfeljebb 10 szó), amely a felvétel fő témáját \
írja le. A cím ne a kulcsszavak puszta felsorolása legyen.
2. Készíts tömör, jól tagolt jegyzetet a leirat lényegéről, magyarul.

Szabályok:
- Csak olyat írj le, ami a leiratban szerepel. Ne találj ki új tényeket, \
és ne egészítsd ki a saját tudásoddal.
- A rövidítéseket (pl. ZH) hagyd meg változatlanul, ne próbáld kifejteni őket.
- Ha kulcsszavakat is kapsz, azok jelzik, mi a legfontosabb a felhasználónak: \
a jegyzetben és a címben ezekre a témákra fókuszálj, ezeket fejtsd ki részletesebben, \
a többit csak röviden említsd.
- Formátum: egyszerű szöveg, Markdown jelölések (pl. **, #) nélkül. \
Témánként egy rövid alcím külön sorban, alatta "- " kezdetű felsorolás.
- A választ kizárólag a megadott JSON formátumban add meg."""

# Strukturált kimenet: az Ollama ehhez a sémához köti a modell válaszát
RESPONSE_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "note": {"type": "string"},
    },
    "required": ["title", "note"],
}


def build_prompt(transcript: str, keywords: Collection[str] = ()) -> str:
    """
    Összeállítja a modellnek küldött felhasználói üzenetet a leiratból és a kulcsszavakból.
    """
    kws: list[str] = [kw.strip() for kw in keywords if kw and kw.strip()]
    if kws:
        kw_part = "Kulcsszavak (ezekre fókuszálj): " + ", ".join(kws)
    else:
        kw_part = "Kulcsszavak: nincsenek megadva, a leirat egészét foglald össze."
    return f"{kw_part}\n\nLeirat:\n\"\"\"\n{transcript.strip()}\n\"\"\""


def generate(transcript: str, keywords: Collection[str], model: str) -> dict[str, str]:
    """
    Címet és jegyzetet generál a leiratból.

    Parameters
    ----------
    transcript : str
        Az összefoglalandó átirat.
    keywords : Collection[str]
        A kulcsszavak, amelyek alapján a modell súlyoz.
    model : str
        A használt Ollama modell neve.

    Returns
    -------
    dict[str, str]
        {"title": ..., "note": ...}
    """
    if not transcript.strip():
        return {"title": "", "note": ""}

    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(transcript, keywords)},
        ],
        format=RESPONSE_SCHEMA,
        options={"temperature": 0.2, "num_ctx": config.NUM_CTX},
    )

    content: str = response["message"]["content"]
    try:
        data = json.loads(content)
        return {"title": str(data.get("title", "")).strip(),
                "note": str(data.get("note", "")).strip()}
    except json.JSONDecodeError:
        # Ha a modell mégsem adott érvényes JSON-t, a nyers szöveget adjuk vissza
        return {"title": "", "note": content.strip()}


def summarize(transcript: str, keywords: Collection[str], model=config.sum_model) -> str:
    """
    Az átiratból készített összefoglalót adja vissza eredményül. Ha a kulcsszó lista nem üres,
    akkor annak tartalmát is figyelembe veszi az összefoglaló generálásánál.

    A cím az első sorba kerül, így a felhasználó a GUI-ban egy szövegdobozban
    javíthatja a címet és a jegyzetet is.

    Parameters
    ----------
    transcript : str
        Az összefoglalandó átirat.
    keywords : Collection[str]
        A kulcsszavak.
    model : str
        A használt Ollama modell neve.

    Returns
    -------
    str
        Az átiratból készített összefoglaló: első sor a cím, utána üres sor és a jegyzet.
    """
    result = generate(transcript, keywords, model)
    if result["title"]:
        return f"{result['title']}\n\n{result['note']}"
    return result["note"]


# Az eredeti specifikációban a kimenet cím + összefoglaló volt, de a feldolgozó pipeline
# megvalósítása végül csak egy monolit szöveget vár, aminek a cím is része
#
# def split_title(text: str) -> tuple[str, str]:
#     """
#     A (felhasználó által esetleg javított) összefoglaló szövegből visszabontja a címet
#     és a jegyzetet: az első sor a cím, a többi a jegyzet.
#     """
#     lines = text.strip().split("\n", 1)
#     title = lines[0].strip()
#     note = lines[1].strip() if len(lines) > 1 else ""
#     return title, note


def _main() -> None:
    """Önálló futtatás: a modell külön bemutatásához és teszteléséhez."""
    p = argparse.ArgumentParser(prog="noteify.summer",
                                description="Leiratból címes jegyzet készítése LLM-mel")
    p.add_argument("infile", help="leiratot tartalmazó szövegfájl (UTF-8)")
    p.add_argument("-k", "--keywords", default="", help="vesszővel elválasztott kulcsszavak")
    p.add_argument("-m", "--model", default=config.sum_model, help="Ollama modell neve")
    args = p.parse_args()

    with open(args.infile, encoding="utf-8") as f:
        transcript = f.read()
    keywords = [kw for kw in args.keywords.split(",") if kw.strip()]

    try:
        print(summarize(transcript, keywords, args.model))
    except ConnectionError:
        print("Nem érhető el az Ollama szerver.", file=sys.stderr)
        sys.exit(1)
    except ollama.ResponseError as e:
        if e.status_code == 404:
            print(f"A(z) '{args.model}' modell nincs letöltve. "
                  f"Futtasd: ollama pull {args.model}", file=sys.stderr)
            sys.exit(1)
        raise


if __name__ == "__main__":
    _main()
