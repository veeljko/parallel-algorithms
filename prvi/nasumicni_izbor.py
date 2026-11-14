"""Jedan generator po procesu; dele ga samo niti tog procesa."""

import numpy as np
from threading import Lock

from konfiguracija import SEME

rng: np.random.Generator | None = None
_inicijalizacija_mutex = Lock()


def inicijalizuj_rng(seme=None) -> np.random.Generator:
    """Kreiraj generator jednom, pre pokretanja niti u ovom procesu."""
    global rng
    with _inicijalizacija_mutex:
        if rng is None:
            if seme is None:
                seme = SEME
            rng = np.random.default_rng(seme)
        return rng


def uzmi_rng() -> np.random.Generator:
    """Vrati postojeci generator, uz inicijalizaciju za samostalan poziv."""
    if rng is None:
        return inicijalizuj_rng()
    return rng
