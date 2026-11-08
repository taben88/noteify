"""
Kulcsszavazó modul a noteify programhoz
"""

def extract(transcript: str) -> set[str]:

    """
    Az átiratból kinyert kulcsszavakat adja vissza eredményül.

    Parameters
    ----------
    transcript : str
        Az kulcsszavazandó átirat.

    Returns
    -------
    set[str]
        A átiratból nyert kulcsszavak.
    """

    kws: set[str] = {"test", "proba", "kulcsszo"}
    # TODO:
    # kulcsszavazas implementalasa, ajanlott kulcsszavak mentese a kws valtozoba
    return kws
