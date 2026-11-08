"""
Összefoglaló modul a noteify programhoz
"""

from typing import Collection

def summerize(transcript: str, keywords: Collection[str] = []):

    """
    Az átiratból készített összefoglalót adja vissza eredményül. Ha a kulcsszó lista nem üres, 
    akkor annak tartalmát is figyelembe veszi az összefoglaló generálásánál.

    Parameters
    ----------
    transcript : str
        Az összefoglalandó átirat.
    keywords : Collection[str]
        A kulcsszavak.

    Returns
    -------
    str
        Az átiratból készített összefoglaló.
    """

    # TODO:
    # osszegzo modell betoltese
    # felparameterezese ollamaval
    # szoveg osszegzese modellel, eredmeny a summed valtozoba
    summed: str = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nullam finibus enim \
                   vel nisi placerat imperdiet. Curabitur fringilla laoreet odio, ut..."
    return summed
    
