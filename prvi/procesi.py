"""Procesne pretrage sa razmenom kandidata, lokalnim budzetima i rokovima.

Zavrsne rezultate prikupljamo porukama preko zasebnog Pipe-a po radniku.
Svaki radnik salje jedan snimak arhive sa metapodacima: arhive su promenljive
velicine, pa poruke ne zahtevaju rezervisanje ni zakljucavanje zajednicke
memorije. Citacke niti i rokovi sprecavaju da recv zaglavljenog radnika
blokira prikupljanje ostalih rezultata. Queue ostaje samo za migraciju.
"""

from collections.abc import Callable
from multiprocessing import get_context
from os import getpid
from queue import Empty, Queue
from threading import Event, Thread
from time import monotonic, perf_counter
from traceback import format_exc

from numpy.random import SeedSequence

from konfiguracija import (
    BROJ_PROCESA, BUDZET_EVALUACIJA, N, SEME, TIMEOUT_PROCESA,
    LAM, LAM_MIN, LAM_MAX, REZIM_LAMBDA,
)
from nasumicni_izbor import inicijalizuj_rng
from razmena_kandidata import RazmenaKandidata

_VREME_ZA_GASENJE = 1.0


def podeli_budzet() -> list[int]:
    """Raspodeli i ostatak: zbir lokalnih limita jednak je ukupnom budzetu."""
    osnovni, ostatak = divmod(BUDZET_EVALUACIJA, BROJ_PROCESA)
    if osnovni < N:
        raise ValueError("Ukupan budzet mora pokriti N pocetnih kandidata po procesu.")
    return [osnovni + (proces_id < ostatak) for proces_id in range(BROJ_PROCESA)]


def raspodeli_lambde(rezim: str) -> list[float]:
    """Mala lambda rafinira resenja, velika istrazuje sire.

    Ravnomeran interval daje postepene strategije po ID-u. Podrazumevani
    interval 0.5..3.5 ima prosek 2.0, isti kao referentna LAM. Jedan proces
    koristi LAM, jer tada nema grupe procesa izmedju kojih delimo strategije.
    """
    if rezim == "iste":
        return [LAM] * BROJ_PROCESA
    if rezim != "razlicite":
        raise ValueError("Jedan eksperiment koristi rezim iste ili razlicite.")
    if BROJ_PROCESA == 1:
        return [LAM]
    if LAM_MIN >= LAM_MAX:
        raise ValueError("Razlicite lambde zahtevaju LAM_MIN < LAM_MAX.")
    korak = (LAM_MAX - LAM_MIN) / (BROJ_PROCESA - 1)
    return [LAM_MIN + proces_id * korak for proces_id in range(BROJ_PROCESA)]


def _radnik(
    proces_id: int, seme, lokalni_budzet: int, lokalna_lam: float,
    rezim: str, izlaz, pretraga: Callable[[int, float, RazmenaKandidata], dict],
    redovi: list, aktivni,
) -> None:
    """Inicijalizuj lokalni RNG jednom i pokreni jednu nezavisnu pretragu."""
    pocetak_rada = perf_counter()
    try:
        inicijalizuj_rng(seme)
        razmena = RazmenaKandidata(proces_id, redovi, aktivni)
        rezultat = pretraga(lokalni_budzet, lokalna_lam, razmena)
        izlaz.send({
            **rezultat,
            "proces_id": proces_id,
            "pid": getpid(),
            "budzet_evaluacija": lokalni_budzet,
            "slucajni_tok": seme.spawn_key,
            "lambda": lokalna_lam,
            "rezim_lambda": rezim,
            "trajanje_procesa_sekundi": perf_counter() - pocetak_rada,
        })
    except BaseException:
        izlaz.send({
            "proces_id": proces_id, "pid": getpid(), "greska": format_exc(),
            "trajanje_procesa_sekundi": perf_counter() - pocetak_rada,
        })
    finally:
        aktivni[proces_id] = 0
        izlaz.close()
        # Feeder niti normalno dovrsavaju slanje. Glavni proces prazni redove
        # zavrsenih primalaca, tako da oni ne mogu zadrzati ove niti pri izlasku.
        for red in redovi:
            red.close()


def _odbacuj_poruke(red, zaustavi: Event) -> None:
    """Samo za sanduce zavrsenog procesa: odbaci zaostale i kasne poruke."""
    while not zaustavi.is_set():
        try:
            red.get(timeout=0.1)
        except Empty:
            continue
        except (EOFError, OSError, ValueError):
            return


def _primi_rezultat(proces_id: int, veza, poruke: Queue) -> None:
    """Citac u glavnom procesu; blokirani recv ne blokira proveru rokova."""
    try:
        try:
            poruka = veza.recv()
        except (EOFError, OSError):
            poruka = {"greska": "Proces se zavrsio bez slanja rezultata."}
        except Exception:
            poruka = {"greska": f"Neispravna zavrsna poruka.\n{format_exc()}"}
        poruke.put((proces_id, poruka, monotonic()))
    finally:
        veza.close()


def _zavrsi_proces(proces, prekini: bool = False) -> bool:
    """Svaki join je vremenski ogranicen; po potrebi koristi terminate/kill."""
    if prekini and proces.is_alive():
        proces.terminate()
    proces.join(timeout=_VREME_ZA_GASENJE)
    uredno_zavrsen = not proces.is_alive() and proces.exitcode == 0
    if proces.is_alive():
        proces.kill()
        proces.join(timeout=_VREME_ZA_GASENJE)
    return uredno_zavrsen


def pokreni_procese(
    pretraga: Callable[[int, float, RazmenaKandidata], dict], rezim: str | None = None
) -> list[dict]:
    """Pokreni procese 0..P-1 sa zasebnim stanjem, tokovima i lokalnim limitima.

    TIMEOUT_PROCESA je maksimalno trajanje od pokretanja procesa do prijema
    cele zavrsne poruke. G zaustavlja samo lokalnu pretragu. Pad ili timeout
    takodje ne prekidaju ostale procese; njihove rezultate prvo prikupimo.
    Vrati i zapise o greskama kako bi glavni proces sacuvao dostupne arhive.
    """
    if rezim is None:
        rezim = REZIM_LAMBDA
    lambde = raspodeli_lambde(rezim)
    kontekst = get_context("spawn")
    semena = SeedSequence(SEME).spawn(BROJ_PROCESA)
    budzeti = podeli_budzet()
    procesi = []
    veze = {}
    citaci = []
    poruke = Queue()
    rezultati = []
    redovi = []
    # Spawn pravi lokalnu kopiju svakom radniku. Promene statusa prenose se
    # iskljucivo kontrolnim porukama kroz njihova sanducad.
    aktivni = [1] * BROJ_PROCESA
    odbacivaci = {}
    zaustavi_odbacivanje = Event()

    def zatvori_sanduce(proces_id: int) -> None:
        aktivni[proces_id] = 0
        if proces_id in odbacivaci:
            return
        nit = Thread(
            target=_odbacuj_poruke,
            args=(redovi[proces_id], zaustavi_odbacivanje),
            daemon=True,
        )
        odbacivaci[proces_id] = nit
        nit.start()
        for sused in range(BROJ_PROCESA):
            if aktivni[sused]:
                redovi[sused].put_nowait({"tip": "zavrsen", "proces_id": proces_id})

    def timeout_poruka(proces_id: int) -> dict:
        return {
            "proces_id": proces_id,
            "pid": veze[proces_id][1].pid,
            "budzet_evaluacija": budzeti[proces_id],
            "lambda": lambde[proces_id],
            "greska": f"Prekoraceno vremensko ogranicenje od {TIMEOUT_PROCESA} s.",
        }

    try:
        # Queue za migraciju je iz istog spawn konteksta kao i procesi.
        # Lokalni red "poruke" iznad sluzi samo citackim nitima glavnog procesa.
        for _ in range(BROJ_PROCESA):
            redovi.append(kontekst.Queue())
        for proces_id, seme in enumerate(semena):
            ulaz, izlaz = kontekst.Pipe(duplex=False)
            proces = kontekst.Process(
                target=_radnik,
                args=(
                    proces_id, seme, budzeti[proces_id], lambde[proces_id],
                    rezim, izlaz, pretraga, redovi, aktivni,
                ),
                name=f"Optimizacija-{proces_id}",
            )
            pocetak = monotonic()
            try:
                proces.start()
            except BaseException:
                ulaz.close()
                raise
            finally:
                izlaz.close()
            procesi.append(proces)
            veze[proces_id] = (ulaz, proces, pocetak + TIMEOUT_PROCESA)
            citac = Thread(target=_primi_rezultat, args=(proces_id, ulaz, poruke), daemon=True)
            citaci.append(citac)
            citac.start()

        preostali = set(veze)

        def obradi_poruku(stavka) -> None:
            proces_id, poruka, primljeno = stavka
            if proces_id not in preostali:
                return
            _, proces, rok = veze[proces_id]
            if primljeno > rok:
                _zavrsi_proces(proces, prekini=True)
                poruka = timeout_poruka(proces_id)
            else:
                if not isinstance(poruka, dict):
                    poruka = {"greska": "Proces nije poslao recnik sa rezultatom."}
                elif not isinstance(poruka.get("arhiva"), dict):
                    poruka.setdefault("greska", "Zavrsna poruka ne sadrzi recnik arhiva.")
                    poruka.pop("arhiva", None)
            # Pretraga je gotova. Ne cekaj sada njegov feeder: primaoci jos mogu
            # racunati. Prazni samo njegovo sanduce i nastavi prikupljanje.
            zatvori_sanduce(proces_id)
            rezultati.append({
                **poruka,
                "proces_id": proces_id,
                "pid": proces.pid,
                "budzet_evaluacija": budzeti[proces_id],
                "lambda": lambde[proces_id],
                "rezim_lambda": rezim,
            })
            preostali.remove(proces_id)

        while preostali:
            rok = min(veze[i][2] for i in preostali)
            cekanje = max(0.0, min(0.25, rok - monotonic()))
            try:
                obradi_poruku(poruke.get(timeout=cekanje))
            except Empty:
                pass
            # Obradi i sve ostale primljene rezultate pre provere rokova.
            while True:
                try:
                    obradi_poruku(poruke.get_nowait())
                except Empty:
                    break

            sada = monotonic()
            for proces_id in list(preostali):
                if sada >= veze[proces_id][2]:
                    _zavrsi_proces(veze[proces_id][1], prekini=True)
                    zatvori_sanduce(proces_id)
                    rezultati.append(timeout_poruka(proces_id))
                    preostali.remove(proces_id)

        # Sada se sanducici svih zavrsenih procesa prazne, pa i preostale
        # feeder niti mogu zavrsiti. Svaki join ostaje vremenski ogranicen.
        for rezultat in rezultati:
            proces = veze[rezultat["proces_id"]][1]
            uredno = _zavrsi_proces(proces)
            if not uredno and "greska" not in rezultat:
                rezultat["greska"] = "Proces nije uredno zavrsen nakon slanja rezultata."

        return sorted(rezultati, key=lambda r: r["proces_id"])
    finally:
        for proces_id in range(BROJ_PROCESA):
            aktivni[proces_id] = 0
        for proces in procesi:
            _zavrsi_proces(proces, prekini=proces.is_alive())
        zaustavi_odbacivanje.set()
        for nit in odbacivaci.values():
            nit.join(timeout=_VREME_ZA_GASENJE)
        for red in redovi:
            # Roditelj salje samo kontrolne poruke. Posle gasenja svih radnika
            # ne treba cekati isporuku neupotrebljivih preostalih obavestenja.
            red.cancel_join_thread()
            red.close()
        for veza, _, _ in veze.values():
            veza.close()
        for citac in citaci:
            citac.join(timeout=_VREME_ZA_GASENJE)
