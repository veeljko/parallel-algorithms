"""Parametri iz ENV_FAJL (podrazumevano .env); sistemske vrednosti imaju prednost.

Relativna putanja ENV_FAJL racuna se od direktorijuma ovog modula.
"""

import os
from math import isfinite
from pathlib import Path

_env_fajl = os.environ.get("ENV_FAJL", ".env")
ENV_PUTANJA = Path(_env_fajl)
if not ENV_PUTANJA.is_absolute():
    ENV_PUTANJA = Path(__file__).resolve().parent / ENV_PUTANJA
ENV_PUTANJA = ENV_PUTANJA.resolve()
if "ENV_FAJL" in os.environ and not ENV_PUTANJA.is_file():
    raise ValueError(f"Konfiguracioni fajl ne postoji: {ENV_PUTANJA}")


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


def _vrednost(ime: str, podrazumevano: str | None = None) -> str:
    vrednost = os.environ.get(ime, _vrednosti_iz_fajla.get(ime, podrazumevano))
    if vrednost is None:
        raise ValueError(
            f"Nedostaje {ime}. Podesi ga u {ENV_PUTANJA} ili u okruzenju. "
            "Za pocetne vrednosti koristi .env.example."
        )
    return vrednost


def _ceo_broj(ime: str, podrazumevano: int | None = None) -> int:
    vrednost = _vrednost(ime, None if podrazumevano is None else str(podrazumevano))
    try:
        return int(vrednost)
    except ValueError as greska:
        raise ValueError(f"{ime} mora biti ceo broj.") from greska


def _realan_broj(ime: str) -> float:
    vrednost = _vrednost(ime)
    try:
        return float(vrednost)
    except ValueError as greska:
        raise ValueError(f"{ime} mora biti realan broj.") from greska


N: int = _ceo_broj("N")
K: int = _ceo_broj("K")
M: int = _ceo_broj("M")
B: int = _ceo_broj("B")
G: int = _ceo_broj("G", podrazumevano=100)
T: int = _ceo_broj("T")
P: int = _ceo_broj("P")
K_RAZMENA: int = _ceo_broj("K_RAZMENA")
E: int = _ceo_broj("E")
TOPOLOGIJA: str = _vrednost("TOPOLOGIJA").strip().lower()
SEME: int = _ceo_broj("SEME")
TIMEOUT_PROCESA: int = _ceo_broj("TIMEOUT_PROCESA")
ALFABET: str = _vrednost("ALFABET")

LAM: float = _realan_broj("LAM")
LAM_MIN: float = _realan_broj("LAM_MIN")
LAM_MAX: float = _realan_broj("LAM_MAX")
REZIM_LAMBDA: str = _vrednost("REZIM_LAMBDA").strip().lower()

# Opisni nazivi koje vec koriste moduli algoritma.
BUDZET_EVALUACIJA = B
BROJ_NITI = T
BROJ_PROCESA = P
E_RAZMENA = E


def parametri_programa() -> dict:
    """Snimak stvarno ucitanih parametara za cuvanje uz rezultate."""
    return {
        "B": B, "N": N, "K": K, "M": M, "G": G, "T": T, "P": P,
        "K_RAZMENA": K_RAZMENA, "E": E, "TOPOLOGIJA": TOPOLOGIJA,
        "LAM": LAM, "LAM_MIN": LAM_MIN, "LAM_MAX": LAM_MAX,
        "REZIM_LAMBDA": REZIM_LAMBDA, "SEME": SEME,
        "TIMEOUT_PROCESA": TIMEOUT_PROCESA, "ALFABET": ALFABET,
    }

if N < 2:
    raise ValueError("N mora biti bar 2.")
if any(vrednost < 1 for vrednost in (K, M, G, BROJ_NITI, BROJ_PROCESA)):
    raise ValueError("K, M, G, T i P moraju biti pozitivni.")
if K_RAZMENA < 0 or E_RAZMENA < 1:
    raise ValueError("K_RAZMENA mora biti nenegativan, a E pozitivan.")
if TOPOLOGIJA not in {"prsten", "svi_svima"}:
    raise ValueError("TOPOLOGIJA mora biti prsten ili svi_svima.")
if SEME < 0:
    raise ValueError("SEME mora biti nenegativan ceo broj.")
if TIMEOUT_PROCESA < 1:
    raise ValueError("TIMEOUT_PROCESA mora biti pozitivan broj sekundi.")
if BUDZET_EVALUACIJA < N * BROJ_PROCESA:
    raise ValueError("Ukupan B mora biti bar N * P.")
if not isfinite(LAM) or LAM < 0:
    raise ValueError("LAM mora biti konacan i nenegativan.")
if not all(isfinite(v) and v >= 0 for v in (LAM_MIN, LAM_MAX)) or LAM_MIN > LAM_MAX:
    raise ValueError("Mora vaziti 0 <= LAM_MIN <= LAM_MAX, uz konacne vrednosti.")
if REZIM_LAMBDA not in {"iste", "razlicite", "poredjenje"}:
    raise ValueError("REZIM_LAMBDA mora biti iste, razlicite ili poredjenje.")
if BROJ_PROCESA > 1 and REZIM_LAMBDA != "iste" and LAM_MIN == LAM_MAX:
    raise ValueError("Za razlicite lambda vrednosti mora vaziti LAM_MIN < LAM_MAX.")
if (
    len(ALFABET) < 2
    or len(set(ALFABET)) != len(ALFABET)
    or any(znak.isspace() for znak in ALFABET)
):
    raise ValueError("ALFABET mora sadrzati bar dva razlicita znaka bez razmaka.")
