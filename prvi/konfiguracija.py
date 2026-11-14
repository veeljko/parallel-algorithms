"""Parametri iz .env pored ovog modula; sistemske promenljive imaju prednost."""

import os
from math import isfinite
from pathlib import Path

ENV_PUTANJA = Path(__file__).resolve().with_name(".env")


def _ucitaj_env(putanja: Path) -> dict[str, str]:
    if not putanja.is_file():
        return {}

    vrednosti = {}
    for broj_reda, red in enumerate(
        putanja.read_text(encoding="utf-8-sig").splitlines(), start=1
    ):
        red = red.strip()
        if not red or red.startswith("#"):
            continue
        ime, separator, vrednost = red.partition("=")
        ime, vrednost = ime.strip(), vrednost.strip()
        if not separator or not ime:
            raise ValueError(f"Neispravan .env red {broj_reda}: ocekuje se IME=vrednost.")
        if vrednost.startswith(("'", '"')):
            if len(vrednost) < 2 or vrednost[-1] != vrednost[0]:
                raise ValueError(f"Nezatvoreni navodnici u .env redu {broj_reda}.")
            vrednost = vrednost[1:-1]
        else:
            vrednost = vrednost.split("#", 1)[0].strip()
        vrednosti[ime] = vrednost
    return vrednosti


_vrednosti_iz_fajla = _ucitaj_env(ENV_PUTANJA)


def _vrednost(ime: str) -> str:
    vrednost = os.environ.get(ime, _vrednosti_iz_fajla.get(ime))
    if vrednost is None:
        raise ValueError(
            f"Nedostaje {ime}. Podesi ga u {ENV_PUTANJA} ili u okruzenju. "
            "Za pocetne vrednosti koristi .env.example."
        )
    return vrednost


def _ceo_broj(ime: str) -> int:
    vrednost = _vrednost(ime)
    try:
        return int(vrednost)
    except ValueError as greska:
        raise ValueError(f"{ime} mora biti ceo broj.") from greska


N: int = _ceo_broj("N")
K: int = _ceo_broj("K")
M: int = _ceo_broj("M")
BUDZET_EVALUACIJA: int = _ceo_broj("BUDZET_EVALUACIJA")
G: int = _ceo_broj("G")
BROJ_NITI: int = _ceo_broj("BROJ_NITI")
ALFABET: str = _vrednost("ALFABET")

_lam_vrednost = _vrednost("LAM")
try:
    LAM: float = float(_lam_vrednost)
except ValueError as greska:
    raise ValueError("LAM mora biti realan broj.") from greska

if N < 2:
    raise ValueError("N mora biti bar 2.")
if any(vrednost < 1 for vrednost in (K, M, G, BROJ_NITI)):
    raise ValueError("K, M, G i BROJ_NITI moraju biti pozitivni.")
if BUDZET_EVALUACIJA < N:
    raise ValueError("BUDZET_EVALUACIJA mora biti bar N.")
if not isfinite(LAM) or LAM < 0:
    raise ValueError("LAM mora biti konacan i nenegativan.")
if (
    len(ALFABET) < 2
    or len(set(ALFABET)) != len(ALFABET)
    or any(znak.isspace() for znak in ALFABET)
):
    raise ValueError("ALFABET mora sadrzati bar dva razlicita znaka bez razmaka.")
