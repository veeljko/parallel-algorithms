"""Asinhrona razmena ocenjenih kandidata po izabranoj topologiji."""

from collections.abc import Callable
from dataclasses import dataclass
from queue import Empty
from typing import Any

from konfiguracija import E_RAZMENA, K_RAZMENA, TOPOLOGIJA


def odredi_susede(proces_id: int, broj_procesa: int) -> list[int]:
    """Vrati odredista slanja bez samog posiljaoca."""
    if broj_procesa < 2:
        return []
    if TOPOLOGIJA == "prsten":
        return [(proces_id + 1) % broj_procesa]
    """"Vrati svima"""
    return [i for i in range(broj_procesa) if i != proces_id]


@dataclass
class RazmenaKandidata:
    """Koristi je samo glavna nit radnog procesa, izmedju lokalnih faza."""

    proces_id: int
    redovi: list
    aktivni: Any
    broj_iteracija: int = 0
    broj_poslatih: int = 0
    broj_primljenih: int = 0

    def primi(self, evidencija: dict) -> list[str]:
        """Preuzmi dostupno, bez evaluacije i bez promene lokalnih brojaca."""
        primljeni = []
        while True:
            try:
                """Za trenutnog procesa prikuplja poruku"""
                poruka = self.redovi[self.proces_id].get_nowait()
            except Empty:
                break
            for sekvenca, ocene in poruka["kandidati"]:
                """Ovde handlujemo (sekvenca, ocene), preskacemo one poznate"""
                # Preskoci i ocenjene i rezervisane (None) sekvence.
                if sekvenca in evidencija:
                    continue
                evidencija[sekvenca] = tuple(ocene)
                primljeni.append(sekvenca)
        self.broj_primljenih += len(primljeni)
        return primljeni

    def zavrsi_iteraciju(
        self,
        arhiva: list[str],
        evidencija: dict,
        mera_razudjenosti: Callable[[list[str]], list[str]],
    ) -> None:
        """Posle svake E-te iteracije posalji do K kandidata svakom susedu."""
        self.broj_iteracija += 1
        if (
            len(self.redovi) < 2
            or K_RAZMENA == 0
            or self.broj_iteracija % E_RAZMENA != 0
        ):
            return
        susedi = [
            i for i in odredi_susede(self.proces_id, len(self.redovi))
            if self.aktivni[i]
        ]
        if not susedi:
            return
        izabrani = (
            mera_razudjenosti(arhiva)[:K_RAZMENA]
            if len(arhiva) > K_RAZMENA
            else list(arhiva)
        )
        if not izabrani:
            return
        poruka = {
            "posiljalac": self.proces_id,
            "kandidati": [(s, tuple(evidencija[s])) for s in izabrani],
        }
        for sused in susedi:
            if self.aktivni[sused]:
                self.redovi[sused].put_nowait(poruka)
                # Broj prenetih kopija: isti kandidat za dva suseda broji se 2.
                self.broj_poslatih += len(izabrani)
