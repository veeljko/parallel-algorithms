"""Nezavisni procesi sa podeljenim budzetom i ogranicenim vremenom rada."""

from collections.abc import Callable
from multiprocessing import get_context
from os import getpid
from queue import Empty, Queue
from threading import Thread
from time import monotonic
from traceback import format_exc

from numpy.random import SeedSequence

from konfiguracija import (
    BROJ_PROCESA, BUDZET_EVALUACIJA, N, SEME, TIMEOUT_PROCESA,
    LAM, LAM_MIN, LAM_MAX, REZIM_LAMBDA,
)
from nasumicni_izbor import inicijalizuj_rng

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
    rezim: str, izlaz, pretraga: Callable[[int, float], dict],
) -> None:
    """Inicijalizuj lokalni RNG jednom i pokreni jednu nezavisnu pretragu."""
    try:
        inicijalizuj_rng(seme)
        rezultat = pretraga(lokalni_budzet, lokalna_lam)
        izlaz.send({
            **rezultat,
            "proces_id": proces_id,
            "pid": getpid(),
            "budzet_evaluacija": lokalni_budzet,
            "slucajni_tok": seme.spawn_key,
            "lambda": lokalna_lam,
            "rezim_lambda": rezim,
        })
    except BaseException:
        izlaz.send({"proces_id": proces_id, "pid": getpid(), "greska": format_exc()})
    finally:
        izlaz.close()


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
    pretraga: Callable[[int, float], dict], rezim: str | None = None
) -> list[dict]:
    """Pokreni procese 0..P-1 sa zasebnim stanjem, tokovima i lokalnim limitima.

    TIMEOUT_PROCESA je maksimalno trajanje od pokretanja procesa do prijema
    cele zavrsne poruke. G zaustavlja samo lokalnu pretragu. Pad ili timeout
    takodje ne prekidaju ostale procese; njihove rezultate prvo prikupimo.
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

    def timeout_poruka(proces_id: int) -> dict:
        return {
            "proces_id": proces_id,
            "pid": veze[proces_id][1].pid,
            "budzet_evaluacija": budzeti[proces_id],
            "lambda": lambde[proces_id],
            "greska": f"Prekoraceno vremensko ogranicenje od {TIMEOUT_PROCESA} s.",
        }

    try:
        for proces_id, seme in enumerate(semena):
            ulaz, izlaz = kontekst.Pipe(duplex=False)
            proces = kontekst.Process(
                target=_radnik,
                args=(
                    proces_id, seme, budzeti[proces_id], lambde[proces_id],
                    rezim, izlaz, pretraga,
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
                uredno = _zavrsi_proces(proces)
                if not isinstance(poruka, dict):
                    poruka = {"greska": "Proces nije poslao recnik sa rezultatom."}
                if not uredno and "greska" not in poruka:
                    poruka = {"greska": "Proces nije uredno zavrsen nakon slanja rezultata."}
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
                    rezultati.append(timeout_poruka(proces_id))
                    preostali.remove(proces_id)

        greske = [r for r in rezultati if "greska" in r]
        if greske:
            opis = "\n".join(f"Proces {r['proces_id']}: {r['greska']}" for r in greske)
            raise RuntimeError(opis)
        return sorted(rezultati, key=lambda r: r["proces_id"])
    finally:
        for proces in procesi:
            _zavrsi_proces(proces, prekini=proces.is_alive())
        for veza, _, _ in veze.values():
            veza.close()
        for citac in citaci:
            citac.join(timeout=_VREME_ZA_GASENJE)
