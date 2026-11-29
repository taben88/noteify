"""
Argumentum parser objektumot inicializáló modul a noteify programhoz
"""

import argparse
import pathlib

parser: argparse.ArgumentParser = argparse.ArgumentParser(prog="noteify",
                                                          description="Alakíts hangfájlokat \
                                                          jegyzetté")
parser.add_argument("infile", help="bemeneti hangfájl elérési útja", type=pathlib.Path)
parser.add_argument("-o", help="kimeneti fájl elérési útja", type=pathlib.Path)
