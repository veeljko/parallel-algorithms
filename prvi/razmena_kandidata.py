"""Asinhrona razmena ocenjenih kandidata po izabranoj topologiji."""

from collections.abc import Callable
from dataclasses import dataclass, field
from queue import Empty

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
    aktivni: list[int]
    broj_iteracija: int = 0
    broj_poslatih: int = 0
    broj_primljenih: int = 0
    broj_primljenih_kopija: int = 0
    broj_poslatih_poruka: int = 0
    broj_primljenih_poruka: int = 0
    poreklo: dict[str, int] = field(default_factory=dict)

    def resetuj_statistiku(self) -> None:
        """Nova lokalna pretraga; vec pristigle poruke ostaju u redu."""
        self.broj_iteracija = 0
        self.broj_poslatih = 0
        self.broj_primljenih = 0
        self.broj_primljenih_kopija = 0
        self.broj_poslatih_poruka = 0
        self.broj_primljenih_poruka = 0
        self.poreklo.clear()

    def primi(self, evidencija: dict) -> list[str]:
        """Preuzmi dostupno, bez evaluacije i bez promene lokalnih brojaca."""
        primljeni = []
        while True:
            try:
                """Za trenutnog procesa prikuplja poruku"""
                poruka = self.redovi[self.proces_id].get_nowait()
            except Empty:
                break
            if poruka.get("tip") == "zavrsen":
                self.aktivni[poruka["proces_id"]] = 0
                continue
            self.broj_primljenih_poruka += 1
            self.broj_primljenih_kopija += len(poruka["kandidati"])
            for sekvenca, ocene in poruka["kandidati"]:
                """Ovde handlujemo (sekvenca, ocene), preskacemo one poznate"""
                # Preskoci i ocenjene i rezervisane (None) sekvence.
                if sekvenca in evidencija:
                    continue
                evidencija[sekvenca] = tuple(ocene)
                izvor = poruka.get("poreklo", {}).get(sekvenca, poruka.get("posiljalac"))
                if izvor is not None:
                    self.poreklo[sekvenca] = izvor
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
            "tip": "kandidati",
            "posiljalac": self.proces_id,
            "kandidati": [(s, tuple(evidencija[s])) for s in izabrani],
            # Sacuvaj prvobitni izvor i kada se kandidat prosledjuje dalje.
            "poreklo": {s: self.poreklo.get(s, self.proces_id) for s in izabrani},
        }
        for sused in susedi:
            if self.aktivni[sused]:
                self.redovi[sused].put_nowait(poruka)
                self.broj_poslatih_poruka += 1
                # Broj prenetih kopija: isti kandidat za dva suseda broji se 2.
                self.broj_poslatih += len(izabrani)
