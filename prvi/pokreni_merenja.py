"""Ponovljiva kampanja P1-P6 za tri semena; izvoz bez I/O u merenom delu."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from izvestavanje import napravi_izvestaje, okruzenje, sacuvaj_json

PROJEKAT = Path(__file__).resolve().parent


def konfiguracije(niti: int, e: int, e_p6: int) -> dict:
    if niti < 4 or e < 1 or e_p6 < 1 or e == e_p6:
        raise ValueError("P2 zahteva bar 4 niti, a pozitivni E za P4 i P6 moraju biti razliciti.")
    return {
        "P1": dict(P=1, T=1, REZIM_LAMBDA="iste", TOPOLOGIJA="prsten", E=e),
        "P2": dict(P=1, T=niti, REZIM_LAMBDA="iste", TOPOLOGIJA="prsten", E=e),
        "P3": dict(P=4, T=1, REZIM_LAMBDA="iste", TOPOLOGIJA="prsten", E=e),
        "P4": dict(P=4, T=1, REZIM_LAMBDA="razlicite", TOPOLOGIJA="prsten", E=e),
        "P5": dict(P=4, T=1, REZIM_LAMBDA="razlicite", TOPOLOGIJA="svi_svima", E=e),
        "P6": dict(P=4, T=1, REZIM_LAMBDA="razlicite", TOPOLOGIJA="prsten", E=e_p6),
    }


def _pokreni(komanda: list[str], env: dict, timeout: float):
    opcije = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {"start_new_session": True}
    proces = subprocess.Popen(komanda, cwd=PROJEKAT, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **opcije)
    try:
        out, err = proces.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # Gasi samo stablo ovog pokretanja, kako radnici ne bi ostali u pozadini.
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(proces.pid), "/T", "/F"],
                           capture_output=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            import signal
            os.killpg(proces.pid, signal.SIGKILL)
        out, err = proces.communicate(timeout=10)
        raise RuntimeError(f"Istekao je spoljasnji limit kampanje.\n{out}\n{err}")
    return proces.returncode, out, err


def _hash_implementacije() -> dict:
    # Evaluator i njegovi podaci se ne otvaraju, ni radi racunanja hash-a.
    imena = ("main.py", "konfiguracija.py", "generisanje_kandidata.py", "nasumicni_izbor.py",
             "razmena_kandidata.py", "procesi.py", "metrike.py", "izvestavanje.py", "pokreni_merenja.py", "test_projekat.py", "kalibracija.py")
    return {ime: hashlib.sha256((PROJEKAT / ime).read_bytes()).hexdigest() for ime in imena}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", help="Bazni env fajl; relativno prema direktorijumu prvi.")
    parser.add_argument("--semena", type=int, nargs=3, default=[42, 43, 44])
    parser.add_argument("--niti", type=int, default=4, help="Broj niti u P2 (bar 4).")
    parser.add_argument("--e", type=int, default=1, help="E za P3, P4 i P5.")
    parser.add_argument("--e-p6", type=int, default=2)
    parser.add_argument("--izlaz", type=Path, default=PROJEKAT / "rezultati")
    parser.add_argument("--izvestaj", type=Path, default=PROJEKAT / "IZVESTAJ.md")
    parser.add_argument("--samo-izvestaj", action="store_true", help="Ponovo obradi vec sacuvana merenja.")
    parser.add_argument("--radnik", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--oznaka", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.env:
        os.environ["ENV_FAJL"] = args.env
    if args.radnik:
        import main as algoritam
        import konfiguracija as cfg
        rezultat = algoritam._izvrsi_eksperiment(cfg.REZIM_LAMBDA)
        rezultat["oznaka"] = args.oznaka
        sacuvaj_json(args.radnik, rezultat)
        return 0

    izlaz, izvestaj = args.izlaz.resolve(), args.izvestaj.resolve()
    if args.samo_izvestaj:
        meta = json.loads((izlaz / "manifest.json").read_text(encoding="utf-8"))
        runs = [json.loads((izlaz / ime).read_text(encoding="utf-8")) for ime in meta["fajlovi"]]
        napravi_izvestaje(runs, meta, izlaz, izvestaj)
        print(f"Izvestaj obnovljen iz sacuvanih podataka: {izvestaj}")
        return 0

    import konfiguracija as cfg
    if len(set(args.semena)) != 3 or any(s < 0 for s in args.semena):
        parser.error("Potrebna su tri razlicita nenegativna semena.")
    if cfg.B % 4 or cfg.B < 4 * cfg.N:
        parser.error("Za P3-P6 B mora biti deljiv sa 4 i bar 4*N.")
    try:
        matrica = konfiguracije(args.niti, args.e, args.e_p6)
    except ValueError as greska:
        parser.error(str(greska))
    izlaz.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update({k: str(v) for k, v in cfg.parametri_programa().items()})
    env.update(ENV_FAJL=str(cfg.ENV_PUTANJA), PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    kod, out, err = _pokreni([sys.executable, "-B", "test_projekat.py", "--json", str(izlaz / "provere.json")], env, 90)
    (izlaz / "provere.log").write_text(out + err, encoding="utf-8")
    if kod:
        raise RuntimeError(f"Provere nisu prosle. Vidi {izlaz / 'provere.log'}")
    provere = json.loads((izlaz / "provere.json").read_text(encoding="utf-8"))
    kod, out, err = _pokreni([sys.executable, "-B", "kalibracija.py"], env, 60)
    if kod:
        raise RuntimeError(f"Kalibracija evaluatora nije uspela.\n{err}")
    kalibracija = json.loads(out)
    sacuvaj_json(izlaz / "kalibracija.json", kalibracija)
    meta = {
        "pocetak_utc": datetime.now(timezone.utc).isoformat(), "okruzenje": okruzenje(),
        "semena": args.semena, "konfiguracije": matrica, "provere": provere,
        "implementacija_sha256": _hash_implementacije(), "fajlovi": [],
        "bazni_parametri": cfg.parametri_programa(),
        "kalibracija_evaluatora": kalibracija,
    }
    runs = []
    for oznaka, param in matrica.items():
        for seme in args.semena:
            run_env = dict(env, **{k: str(v) for k, v in param.items()}, SEME=str(seme))
            ime = f"{oznaka}_seme_{seme}.json"
            print(f"{oznaka}, seme={seme}, {param['P']} x {param['T']}, E={param['E']}...", flush=True)
            kod, out, err = _pokreni(
                [sys.executable, "-B", str(Path(__file__).resolve()), "--radnik", str(izlaz / ime), "--oznaka", oznaka],
                run_env, cfg.TIMEOUT_PROCESA + 30 + 4 * param["P"],
            )
            (izlaz / f"{oznaka}_seme_{seme}.log").write_text(out + err, encoding="utf-8")
            if kod or not (izlaz / ime).is_file():
                raise RuntimeError(f"Pokretanje {oznaka}/{seme} nije dalo rezultat. Vidi odgovarajuci .log.")
            rezultat = json.loads((izlaz / ime).read_text(encoding="utf-8"))
            runs.append(rezultat)
            meta["fajlovi"].append(ime)
            sacuvaj_json(izlaz / "manifest.json", meta)
            print(f"  {rezultat['trajanje_sekundi']:.3f} s; zavrseno={rezultat['broj_zavrsenih_evaluacija']}; arhiva={len(rezultat['arhiva'])}", flush=True)
    napravi_izvestaje(runs, meta, izlaz, izvestaj)
    print(f"Sacuvano {len(runs)} pokretanja. Izvestaj: {izvestaj}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
