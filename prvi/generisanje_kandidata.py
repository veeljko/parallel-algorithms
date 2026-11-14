"""Izbor roditelja, ukrstanje, mutacije i radna petlja za nove kandidate."""

from dataclasses import dataclass, field
from math import isfinite
from threading import Event, Lock

from konfiguracija import ALFABET as alfabet, K, M, G, LAM
from nasumicni_izbor import uzmi_rng


def _izvuci_mutacije(duzina: int, broj_promena: int) -> list[int]:
    """Izaberi broj_promena razlicitih indeksa bez vracanja."""
    rng = uzmi_rng()
    return [
        int(i) for i in rng.choice(duzina, size=broj_promena, replace=False)
    ]


def _primeni_mutacije(sekvenca: str, pozicije: list[int]) -> str:
    """Za svaku poziciju izaberi drugo slovo pozivom rng.choice(skup)."""
    rng = uzmi_rng()
    mutant = list(sekvenca)
    for pozicija in pozicije:
        skup = [slovo for slovo in alfabet if slovo != mutant[pozicija]]
        mutant[pozicija] = str(rng.choice(skup))
    return "".join(mutant)


def mutiraj_sekvencu(sekvenca: str) -> str:
    """Promeni od 1 do k razlicitih pozicija, svaki put drugim znakom."""
    if not 1 <= K <= len(sekvenca):
        raise ValueError("k mora biti izmedju 1 i duzine sekvence.")
    if any(znak not in alfabet for znak in sekvenca):
        raise ValueError("Sekvenca sme da sadrzi samo znakove iz alfabeta.")

    rng = uzmi_rng()
    broj_promena = int(rng.integers(1, K + 1))
    pozicije = _izvuci_mutacije(len(sekvenca), broj_promena)
    return _primeni_mutacije(sekvenca, pozicije)


def mutiraj_poasonovo(
    sekvenca: str, stanje: "StanjeGenerisanja | None" = None
) -> str:
    """Mutiraj s razlicitih pozicija, gde je s ~ Poisson(lam)."""
    lam = LAM if stanje is None else stanje.lam
    if not isfinite(lam) or lam < 0:
        raise ValueError("Parametar lam mora biti konacan i nenegativan.")
    if any(znak not in alfabet for znak in sekvenca):
        raise ValueError("Sekvenca sme da sadrzi samo znakove iz alfabeta.")

    rng = uzmi_rng()
    broj_promena = min(int(rng.poisson(lam)), len(sekvenca))
    pozicije = _izvuci_mutacije(len(sekvenca), broj_promena)
    return _primeni_mutacije(sekvenca, pozicije)


def _izvuci_slucajne_odluke(
    broj_roditelja: int, duzina: int, lam: float
) -> tuple[int, int, int, list[int]]:
    """Izvuci roditelje, presek i pozicije mutacija iz zajednickog rng."""
    rng = uzmi_rng()
    i, j = rng.choice(broj_roditelja, size=2, replace=False)
    presek = int(rng.integers(1, duzina))
    broj_promena = min(int(rng.poisson(lam)), duzina)
    pozicije = _izvuci_mutacije(duzina, broj_promena)
    return int(i), int(j), presek, pozicije


def _sastavi_kandidata(
    roditelji: list[str], odluke: tuple[int, int, int, list[int]]
) -> str:
    """Ukrsti roditelje i primeni mutacije bez zakljucavanja deljenog stanja."""
    i, j, presek, pozicije = odluke
    ukrstena = roditelji[i][:presek] + roditelji[j][presek:]
    return _primeni_mutacije(ukrstena, pozicije)


@dataclass
class StanjeGenerisanja:
    """Jedno deljeno stanje za pocetnu evaluaciju i sve radne niti."""

    evidencija: dict[str, tuple[float, float, float] | None] = field(default_factory=dict)
    broj_evaluacija: int = 0
    broj_zavrsenih_evaluacija: int = 0
    max_broj_evaluacija: int | None = None
    maks_pokusaja: int = G
    pokusaji_count: int = 0
    lam: float = LAM
    mutex: Lock = field(default_factory=Lock, repr=False)
    zaustavi: Event = field(default_factory=Event, repr=False)


def _oceni_rezervisanog_kandidata(
    sekvenca: str, stanje: StanjeGenerisanja
) -> None:
    """Oceni vec rezervisanog kandidata bez drzanja mutexa tokom evaluacije."""
    try:
        from oceni import oceni

        ocene = tuple(oceni(sekvenca))
        if len(ocene) != 3:
            raise ValueError("Funkcija oceni mora da vrati tacno tri ocene.")
        with stanje.mutex:
            stanje.evidencija[sekvenca] = ocene
            stanje.broj_zavrsenih_evaluacija += 1
    finally:
        with stanje.mutex:
            if stanje.evidencija.get(sekvenca) is None:
                stanje.evidencija.pop(sekvenca, None)
                stanje.zaustavi.set()


def oceni_sekvence(sekvence: list[str], stanje: StanjeGenerisanja) -> None:
    """Oceni nove sekvence i preskoci ocenjene ili vec rezervisane."""
    for sekvenca in sekvence:
        with stanje.mutex:
            if sekvenca in stanje.evidencija:
                continue
            stanje.evidencija[sekvenca] = None
            stanje.broj_evaluacija += 1
        _oceni_rezervisanog_kandidata(sekvenca, stanje)


def _ima_mesta_za_kandidata(
    novi_kandidati: list[str], stanje: StanjeGenerisanja
) -> bool:
    """Proveri limite dok je stanje.mutex zakljucan."""
    if stanje.zaustavi.is_set():
        return False
    if (
        stanje.max_broj_evaluacija is not None
        and stanje.broj_evaluacija >= stanje.max_broj_evaluacija
    ) or stanje.pokusaji_count >= stanje.maks_pokusaja:
        stanje.zaustavi.set()
        return False
    return len(novi_kandidati) < M


def _rezervisi_kandidata(
    kandidat: str, novi_kandidati: list[str], stanje: StanjeGenerisanja
) -> bool:
    """Zajedno rezervisi sekvencu, mesto u M i jedan poziv ocenjivaca."""
    with stanje.mutex:
        # Druge niti su tokom generisanja mogle popuniti M ili potrositi budzet.
        if not _ima_mesta_za_kandidata(novi_kandidati, stanje):
            return False
        if kandidat in stanje.evidencija:
            stanje.pokusaji_count += 1
            if stanje.pokusaji_count >= stanje.maks_pokusaja:
                stanje.zaustavi.set()
            return False

        stanje.evidencija[kandidat] = None
        novi_kandidati.append(kandidat)
        stanje.broj_evaluacija += 1
        stanje.pokusaji_count = 0
        return True


def generisi_novog_kandidata(
    populacija: list[str],
    novi_kandidati: list[str],
    stanje: StanjeGenerisanja,
) -> None:
    """Radna nit generise i ocenjuje kandidate do M, budzeta ili stop signala.

    Sve provere i rezervacije deljenog stanja su u ovom modulu.
    Sastavljanje kandidata i ocenjivanje rade van mutexa.
    Prihvaceni kandidati zavrsavaju evaluaciju i posle stop signala.
    """
    if M < 1:
        raise ValueError("m mora biti pozitivan.")
    if not isfinite(stanje.lam) or stanje.lam < 0:
        raise ValueError("Parametar lam mora biti konacan i nenegativan.")
    if stanje.maks_pokusaja < 1:
        raise ValueError("Broj pokusaja mora biti pozitivan.")

    roditelji = list(dict.fromkeys(populacija))
    if len(roditelji) < 2:
        raise ValueError("Potrebna su bar dva razlicita kandidata u populaciji.")
    duzina = len(roditelji[0])
    if duzina < 2 or any(len(s) != duzina for s in roditelji):
        raise ValueError("Roditelji moraju imati istu duzinu od bar dva znaka.")
    if any(znak not in alfabet for s in roditelji for znak in s):
        raise ValueError("Roditelji smeju da sadrze samo znakove iz alfabeta.")

    while not stanje.zaustavi.is_set():
        with stanje.mutex:
            if not _ima_mesta_za_kandidata(novi_kandidati, stanje):
                return

        odluke = _izvuci_slucajne_odluke(len(roditelji), duzina, stanje.lam)
        kandidat = _sastavi_kandidata(roditelji, odluke)
        if _rezervisi_kandidata(kandidat, novi_kandidati, stanje):
            _oceni_rezervisanog_kandidata(kandidat, stanje)
