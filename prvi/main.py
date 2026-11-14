from concurrent.futures import ThreadPoolExecutor
from math import comb, inf, isfinite
from multiprocessing import freeze_support
from threading import Lock
from time import perf_counter

from konfiguracija import (
    N, K, M, BUDZET_EVALUACIJA, LAM, G, BROJ_NITI, REZIM_LAMBDA, TOPOLOGIJA,
    parametri_programa,
)
from procesi import pokreni_procese
from razmena_kandidata import RazmenaKandidata
from generisanje_kandidata import (
    StanjeGenerisanja,
    alfabet,
    generisi_novog_kandidata,
    mutiraj_poasonovo,
    mutiraj_sekvencu,
    oceni_sekvence,
)

populacija: list[str] = []
pareto_arhiva: list[str] = []
# Rangovi i mere svih kandidata iz poslednjeg rangiranja, po sekvenci.
rangovi: dict[str, int] = {}
razudjenosti: dict[str, float] = {}
trajanja_iteracija: list[float] = []
stanje = StanjeGenerisanja()
evidencija = stanje.evidencija
razmena: RazmenaKandidata | None = None

pocetna_sekvenca: str = "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"


class NemaNovihKandidata(RuntimeError):
    """Zadati broj uzastopnih pokusaja dao je samo poznate sekvence."""


def generisi_populaciju() -> list[str]:
    """Vrati pocetnu sekvencu i n-1 razlicitih mutanata te sekvence."""
    if N < 1:
        raise ValueError("n mora biti pozitivan.")
    if not 1 <= K <= len(pocetna_sekvenca):
        raise ValueError("k mora biti izmedju 1 i duzine pocetne sekvence.")
    if any(znak not in alfabet for znak in pocetna_sekvenca):
        raise ValueError("Pocetna sekvenca sadrzi znak van alfabeta.")

    # Provera sprecava beskrajno trazenje ako nema dovoljno mutanata.
    broj_mogucih = 1 + sum(
        comb(len(pocetna_sekvenca), broj) * (len(alfabet) - 1) ** broj
        for broj in range(1, K + 1)
    )
    if N > broj_mogucih:
        raise ValueError("Za zadato k ne postoji dovoljno razlicitih sekvenci.")

    sekvence = [pocetna_sekvenca]
    vidjene = {pocetna_sekvenca}
    while len(sekvence) < N:
        mutant = mutiraj_sekvencu(pocetna_sekvenca)
        if mutant in vidjene:
            continue
        vidjene.add(mutant)
        sekvence.append(mutant)
    return sekvence


def dominira(
    ocene_a: tuple[float, float, float],
    ocene_b: tuple[float, float, float],
) -> bool:
    """Sva tri kriterijuma se maksimizuju; jednake ocene ne dominiraju."""
    return all(a >= b for a, b in zip(ocene_a, ocene_b)) and any(
        a > b for a, b in zip(ocene_a, ocene_b)
    )
broj_dominatora_mutex = None
def proveri_dominantnost(i: int, kandidati: list[str], dominirani: dict[str, list[str]], broj_dominatora: dict[str, int]):
    global broj_dominatora_mutex

    a = kandidati[i]
    for b in kandidati[i+1: ]:
        if dominira(evidencija[a], evidencija[b]):
            dominirani[a].append(b)
            with broj_dominatora_mutex[b]:
                broj_dominatora[b] += 1
        elif dominira(evidencija[b], evidencija[a]):
            dominirani[b].append(a)
            with broj_dominatora_mutex[a]:
                broj_dominatora[a] += 1
        

def rangiraj_sekvence(sekvence: list[str]) -> list[list[str]]:
    """Vrati Pareto slojeve bez duplikata i sekvenci koje su jos u obradi."""
    kandidati = list(dict.fromkeys(sekvence))

    dominirani: dict[str, list[str]] = {s: [] for s in kandidati}
    broj_dominatora = {s: 0 for s in kandidati}

    global broj_dominatora_mutex
    broj_dominatora_mutex = {s: Lock() for s in kandidati}

    with ThreadPoolExecutor(max_workers=BROJ_NITI) as executor:
        poslovi = [
            executor.submit(
                proveri_dominantnost,
                i,
                kandidati,
                dominirani,
                broj_dominatora,
            )
            for i in range(len(kandidati))
        ]

        for posao in poslovi:
            posao.result()


    #Toplosko sortiranje
    slojevi: list[list[str]] = []
    trenutni = [s for s in kandidati if broj_dominatora[s] == 0]
    while trenutni:
        slojevi.append(trenutni)
        sledeci = []
        for sekvenca in trenutni:
            for kandidat in dominirani[sekvenca]:
                broj_dominatora[kandidat] -= 1
                if broj_dominatora[kandidat] == 0:
                    sledeci.append(kandidat)
        trenutni = sledeci
    return slojevi


def mera_razudjenosti(sekvence: list[str]) -> list[str]:
    """Sacuvaj mere sloja i vrati ga sortiranog po opadajucoj razudjenosti."""
    kandidati = list(dict.fromkeys(sekvence))
    oceni_sekvence(kandidati, stanje)
    kandidati = [s for s in kandidati if evidencija[s] is not None]
    if len(kandidati) <= 2:
        # Svi kandidati su krajnji i imaju beskonacnu meru.
        razudjenosti.update({s: inf for s in kandidati})
        return kandidati

    razudjenost = {s: 0.0 for s in kandidati}
    for kriterijum in range(3):
        sortirani = sorted(kandidati, key=lambda s: evidencija[s][kriterijum])
        minimum = evidencija[sortirani[0]][kriterijum]
        maksimum = evidencija[sortirani[-1]][kriterijum]
        raspon = maksimum - minimum
        if raspon == 0:
            continue

        razudjenost[sortirani[0]] = inf
        razudjenost[sortirani[-1]] = inf
        for i in range(1, len(sortirani) - 1):
            prethodna = evidencija[sortirani[i - 1]][kriterijum]
            sledeca = evidencija[sortirani[i + 1]][kriterijum]
            razudjenost[sortirani[i]] += (sledeca - prethodna) / raspon

    razudjenosti.update(razudjenost)
    return sorted(kandidati, key=lambda s: razudjenost[s], reverse=True)


def izracunaj_rangove_i_razudjenost(sekvence: list[str]) -> list[list[str]]:
    """Rangiraj skup i izracunaj razudjenost svakog sloja, nezavisno od izbora.

    Recnici pripadaju lokalnom procesu. Vrednosti se odnose na ceo skup ovog
    rangiranja, pa obuhvataju i kandidate koji nece stati u novu populaciju.
    Redosled kandidata unutar slojeva ostaje isti.
    """
    slojevi = rangiraj_sekvence(sekvence)
    rangovi.clear()
    razudjenosti.clear()
    for rang, sloj in enumerate(slojevi, start=1):
        rangovi.update({s: rang for s in sloj})
        mera_razudjenosti(sloj)
    return slojevi


def azuriraj(novi_kandidati: list[str]) -> None:
    """Azuriraj populaciju iste velicine N i sacuvaj ceo prvi sloj u arhivi."""
    n = len(populacija)
    if n == 0:
        raise ValueError("Najpre inicijalizuj populaciju.")

    kandidati = list(dict.fromkeys(populacija + pareto_arhiva + novi_kandidati))
    if any(evidencija.get(s) is None for s in kandidati):
        raise ValueError("Svi kandidati za azuriranje moraju biti ocenjeni.")
    slojevi = izracunaj_rangove_i_razudjenost(kandidati)
    nova_populacija: list[str] = []
    for sloj in slojevi:
        preostalo = n - len(nova_populacija)
        if len(sloj) <= preostalo:
            nova_populacija.extend(sloj)
        else:
            sortirani = sorted(sloj, key=lambda s: razudjenosti[s], reverse=True)
            nova_populacija.extend(sortirani[:preostalo])
        if len(nova_populacija) == n:
            break

    if len(nova_populacija) != n:
        raise ValueError("Nema dovoljno razlicitih ocenjenih kandidata za populaciju.")
    pareto_arhiva[:] = slojevi[0]
    populacija[:] = nova_populacija

def next_iteracija() -> list[str]:
    """Primi migrante, prikupi m lokalnih kandidata i azuriraj populaciju/arhivu.

    Tokom generisanja koristi se nepromenjena trenutna populacija.
    Budzet je ukupan broj poziva ocenjivaca, ukljucujuci pocetnu populaciju.
    Posle g uzastopnih duplikata ili trosenja budzeta zavrsava se ranije.
    Vracena lista sadrzi samo lokalno ocenjene kandidate; duzina manja od m
    oznacava da je dostignut neki od uslova zaustavljanja. Primljeni kandidati
    ucestvuju u azuriranju, a slanje sledi posle svake E-te zavrsene iteracije.
    """
    pocetak_iteracije = perf_counter()
    if M < 1:
        raise ValueError("m mora biti pozitivan.")
    if G < 1:
        raise ValueError("g mora biti pozitivan.")
    if BROJ_NITI < 1:
        raise ValueError("Broj niti mora biti pozitivan.")
    if not isfinite(stanje.lam) or stanje.lam < 0:
        raise ValueError("Parametar lam mora biti konacan i nenegativan.")
    if stanje.max_broj_evaluacija is None:
        stanje.max_broj_evaluacija = BUDZET_EVALUACIJA
    if stanje.max_broj_evaluacija < 0:
        raise ValueError("Budzet evaluacija mora biti nenegativan.")
    if not populacija:
        raise ValueError("Najpre inicijalizuj populaciju.")


    stanje.maks_pokusaja = G
    # Prijem je u glavnoj niti procesa, pre pokretanja radnih niti.
    primljeni_kandidati = razmena.primi(evidencija) if razmena is not None else []

    novi_kandidati: list[str] = []
    with ThreadPoolExecutor(max_workers=BROJ_NITI) as executor:
        poslovi = [
            executor.submit(
                generisi_novog_kandidata, populacija, novi_kandidati, stanje
            )
            for _ in range(BROJ_NITI)
        ]
        for posao in poslovi:
            posao.result()

    # Sve zapocete evaluacije su zavrsene, pa nema None ocena u ovom skupu.
    azuriraj(novi_kandidati + primljeni_kandidati)
    if razmena is not None:
        razmena.zavrsi_iteraciju(pareto_arhiva, evidencija, mera_razudjenosti)
    trajanja_iteracija.append(perf_counter() - pocetak_iteracije)
    # Primljene sekvence ne ulaze u M niti uticu na uslov prekida u optimizuj.
    return novi_kandidati


def optimizuj() -> dict[str, tuple[float, float, float]]:
    """Pokreni novu optimizaciju i vrati Pareto arhivu sa njenim ocenama.

    Lokalni budzet iz stanja obuhvata i n pocetnih kandidata, pa mora
    biti bar n. Duplikati se ne ocenjuju i ne trose budzet.
    Pretraga se zavrsava kada se potrosi budzet ili g uzastopnih pokusaja
    generisanja daje samo poznate sekvence. Novi kandidat resetuje taj niz.

    Svaki poziv zapocinje nov eksperiment: evidencija, arhiva i brojac se
    prazne jednom na pocetku, a zatim zadrzavaju kroz sve iteracije.
    Postojeci NumPy generator se ne kreira ponovo.
    """
    if N < 2:
        raise ValueError("Za izbor dva razlicita roditelja n mora biti bar 2.")
    if M < 1:
        raise ValueError("m mora biti pozitivan.")
    if G < 1:
        raise ValueError("g mora biti pozitivan.")
    if BROJ_NITI < 1:
        raise ValueError("Broj niti mora biti pozitivan.")
    if not isfinite(stanje.lam) or stanje.lam < 0:
        raise ValueError("Parametar lam mora biti konacan i nenegativan.")
    lokalni_budzet = stanje.max_broj_evaluacija
    if lokalni_budzet is None:
        lokalni_budzet = BUDZET_EVALUACIJA
    if lokalni_budzet < N:
        raise ValueError("Budzet mora pokriti svih n kandidata pocetne populacije.")

    pocetna_populacija = generisi_populaciju()
    evidencija.clear()
    pareto_arhiva.clear()
    rangovi.clear()
    razudjenosti.clear()
    trajanja_iteracija.clear()
    if razmena is not None:
        razmena.resetuj_statistiku()
    stanje.broj_evaluacija = 0
    stanje.broj_zavrsenih_evaluacija = 0
    stanje.max_broj_evaluacija = lokalni_budzet
    stanje.maks_pokusaja = G
    stanje.pokusaji_count = 0
    stanje.zaustavi.clear()
    populacija[:] = pocetna_populacija
    oceni_sekvence(populacija, stanje)
    slojevi = izracunaj_rangove_i_razudjenost(populacija)
    pareto_arhiva[:] = slojevi[0]

    while stanje.broj_evaluacija < stanje.max_broj_evaluacija and not stanje.zaustavi.is_set():
        novi_kandidati = next_iteracija()
        if len(novi_kandidati) < M:
            # Iteracija je vec sacuvala sve do tada ocenjene kandidate.
            break

    rezultat: dict[str, tuple[float, float, float]] = {}
    for sekvenca in pareto_arhiva:
        ocene = evidencija[sekvenca]
        if ocene is not None:
            rezultat[sekvenca] = ocene
    return rezultat


def pretraga_procesa(
    lokalni_budzet: int, lokalna_lam: float, razmena_procesa: RazmenaKandidata
) -> dict:
    """Izvrsi lokalne iteracije i vrati snimak rezultata samo ovog procesa."""
    if lokalni_budzet < N:
        raise ValueError("Lokalni budzet mora pokriti pocetnu populaciju.")
    if not isfinite(lokalna_lam) or lokalna_lam < 0:
        raise ValueError("Lokalna lambda mora biti konacna i nenegativna.")
    global razmena
    razmena = razmena_procesa
    stanje.max_broj_evaluacija = lokalni_budzet
    stanje.lam = lokalna_lam
    arhiva = optimizuj()
    poreklo_arhive = {s: razmena.poreklo.get(s, razmena.proces_id) for s in arhiva}
    razlog = (
        "budzet_evaluacija"
        if stanje.broj_evaluacija >= lokalni_budzet
        else "nema_novih_kandidata"
    )
    return {
        "arhiva": arhiva,
        "broj_evaluacija": stanje.broj_evaluacija,
        "broj_zavrsenih_evaluacija": stanje.broj_zavrsenih_evaluacija,
        "budzet_evaluacija": lokalni_budzet,
        "lambda": stanje.lam,
        "velicina_populacije": len(populacija),
        "velicina_evidencije": len(evidencija),
        "neuspesni_pokusaji": stanje.pokusaji_count,
        "broj_iteracija": razmena.broj_iteracija,
        "primljeni_kandidati": razmena.broj_primljenih,
        "poslati_kandidati": razmena.broj_poslatih,
        "primljene_kopije_kandidata": razmena.broj_primljenih_kopija,
        "poslate_poruke": razmena.broj_poslatih_poruka,
        "primljene_poruke": razmena.broj_primljenih_poruka,
        "poreklo_arhive": poreklo_arhive,
        "lokalno_evaluirane_sekvence": [s for s in evidencija if s not in razmena.poreklo],
        "tacke_iz_drugih_procesa": sum(i != razmena.proces_id for i in poreklo_arhive.values()),
        "trajanja_iteracija_sekundi": list(trajanja_iteracija),
        "prosecno_trajanje_iteracije_sekundi": (
            sum(trajanja_iteracija) / len(trajanja_iteracija) if trajanja_iteracija else 0.0
        ),
        "razlog_zavrsetka": razlog,
    }


def _ispisi_rezultate(rezultati: list[dict]) -> None:
    for rezultat in rezultati:
        print(f"\nProces {rezultat['proces_id']} (PID {rezultat['pid']})")
        if "greska" in rezultat:
            print(f"Greska: {rezultat['greska']}")
            if "arhiva" not in rezultat:
                print("Lokalna arhiva nije dostupna.")
                print(f"Broj evaluacija: {rezultat.get('broj_evaluacija', 'nepoznat')}")
                continue
        print(f"Broj evaluacija: {rezultat.get('broj_evaluacija', 'nepoznat')}")
        print(f"Zavrsenih evaluacija: {rezultat.get('broj_zavrsenih_evaluacija', 'nepoznato')}")
        print(f"Lokalni budzet evaluacija: {rezultat['budzet_evaluacija']}")
        print(f"Lambda mutacije: {rezultat['lambda']:.6g}")
        print(f"Zavrsenih lokalnih iteracija: {rezultat.get('broj_iteracija', 'nepoznato')}")
        print(f"Primljenih novih kandidata: {rezultat.get('primljeni_kandidati', 'nepoznato')}")
        print(f"Kopija kandidata poslatih susedima: {rezultat.get('poslati_kandidati', 'nepoznato')}")
        print(f"Velicina populacije: {rezultat.get('velicina_populacije', 'nepoznato')}")
        print(f"Razlog zavrsetka: {rezultat.get('razlog_zavrsetka', 'nepoznat')}")
        print(f"Broj resenja u Pareto arhivi: {len(rezultat['arhiva'])}")
        for sekvenca, ocene in rezultat["arhiva"].items():
            print(f"{sekvenca}: {ocene}")


def _arhiva_eksperimenta(rezultati: list[dict]) -> dict:
    """Spoji dostupne arhive, ukloni duplikate sekvenci i dominirane kandidate."""
    objedinjena = {}
    for rezultat in rezultati:
        objedinjena.update(rezultat.get("arhiva", {}))
    return {
        sekvenca: ocene
        for sekvenca, ocene in objedinjena.items()
        if not any(dominira(druge, ocene) for druge in objedinjena.values())
    }


def spoji_rezultate(rezultati: list[dict]) -> dict:
    """Zavrsno spajanje u glavnom procesu, istom dominacijom kao u pretrazi.

    Metapodaci svakog radnika i greske ostaju dostupni. Broj evaluacija je
    zbir poznatih brojaca; dodatna oznaka govori da li je taj zbir potpun.
    Arhiva primljena pre problema pri gasenju radnika takodje se zadrzava.
    """
    greske = [r for r in rezultati if "greska" in r]
    bez_brojaca = [r["proces_id"] for r in rezultati if "broj_evaluacija" not in r]
    vremena = [t for r in rezultati for t in r.get("trajanja_iteracija_sekundi", [])]
    return {
        "arhiva": _arhiva_eksperimenta(rezultati),
        "rezultati": rezultati,
        "greske": greske,
        "potpun": not greske,
        "broj_evaluacija": sum(r.get("broj_evaluacija", 0) for r in rezultati),
        "broj_evaluacija_poznat": not bez_brojaca,
        "broj_zavrsenih_evaluacija": sum(r.get("broj_zavrsenih_evaluacija", 0) for r in rezultati),
        "broj_zavrsenih_evaluacija_poznat": all("broj_zavrsenih_evaluacija" in r for r in rezultati),
        "prosecno_trajanje_iteracije_sekundi": sum(vremena) / len(vremena) if vremena else 0.0,
        "procesi_bez_broja_evaluacija": bez_brojaca,
        "budzet_evaluacija": BUDZET_EVALUACIJA,
    }


def _izvrsi_eksperiment(rezim: str) -> dict:
    pocetak = perf_counter()
    rezultat = spoji_rezultate(pokreni_procese(pretraga_procesa, rezim))
    rezultat["trajanje_sekundi"] = perf_counter() - pocetak
    rezultat["parametri"] = {**parametri_programa(), "REZIM_LAMBDA": rezim, "POCETNA_SEKVENCA": pocetna_sekvenca}
    return rezultat


def _ispisi_konacni_rezultat(rezultat: dict) -> None:
    print("\n=== Konacna objedinjena Pareto arhiva ===")
    if not rezultat["potpun"]:
        print("Nepotpun rezultat: spajaju se samo dostupne lokalne arhive.")
    print(f"Broj resenja: {len(rezultat['arhiva'])}")
    for sekvenca, ocene in rezultat["arhiva"].items():
        print(f"{sekvenca}: {ocene}")
    naziv = "Ukupan broj evaluacija" if rezultat["broj_evaluacija_poznat"] else "Poznat broj evaluacija"
    print(f"{naziv}: {rezultat['broj_evaluacija']} / {rezultat['budzet_evaluacija']}")
    if not rezultat["broj_evaluacija_poznat"]:
        print(f"Nedostaju brojaci evaluacija procesa: {rezultat['procesi_bez_broja_evaluacija']}")
    print(f"Trajanje eksperimenta: {rezultat['trajanje_sekundi']:.3f} s")


def _strogo_pokrice(prva: dict, druga: dict) -> float:
    """Udeo resenja druge arhive kojima neko resenje prve strogo dominira."""
    if not druga:
        return 0.0
    return sum(
        any(dominira(ocene_a, ocene_b) for ocene_a in prva.values())
        for ocene_b in druga.values()
    ) / len(druga)


def uporedi_rezime() -> dict:
    """Referentni i razliciti rezim dobijaju isti B i iste pocetne tokove.

    Ovo su dva zasebna eksperimenta: ukupno najvise 2 * B evaluacija.
    Broj resenja sam po sebi ne odredjuje kvalitet; prikazi i strogo pokrice.
    """
    eksperimenti = {}
    for rezim in ("iste", "razlicite"):
        rezultat = _izvrsi_eksperiment(rezim)
        eksperimenti[rezim] = rezultat
        print(f"\n=== Rezim lambda: {rezim} ===")
        _ispisi_rezultate(rezultat["rezultati"])
        _ispisi_konacni_rezultat(rezultat)

    razlicite = eksperimenti["razlicite"]["arhiva"]
    iste = eksperimenti["iste"]["arhiva"]
    print("\n=== Poredjenje arhiva ===")
    if not all(eksperimenti[rezim]["potpun"] for rezim in ("iste", "razlicite")):
        print("Poredjenje koristi nepotpune rezultate: neki procesi su prijavili gresku.")
    if not razlicite or not iste:
        eksperimenti["strogo_pokrice"] = {
            "razlicite_nad_iste": None,
            "iste_nad_razlicite": None,
        }
        print("Poredjenje pokrica nije moguce: najmanje jedna arhiva je prazna.")
        return eksperimenti
    eksperimenti["strogo_pokrice"] = {
        "razlicite_nad_iste": _strogo_pokrice(razlicite, iste),
        "iste_nad_razlicite": _strogo_pokrice(iste, razlicite),
    }
    pokrice = eksperimenti["strogo_pokrice"]
    print(f"Udeo referentnih resenja kojima razlicite lambde dominiraju: {pokrice['razlicite_nad_iste']:.2%}")
    print(f"Udeo razlicitih resenja kojima ista lambda dominira: {pokrice['iste_nad_razlicite']:.2%}")
    return eksperimenti


def main() -> dict:
    """Pokreni izabrani rezim ili poredjenje dva zasebna eksperimenta."""
    print(f"Topologija razmene: {TOPOLOGIJA}")
    if REZIM_LAMBDA == "poredjenje":
        return uporedi_rezime()
    rezultat = _izvrsi_eksperiment(REZIM_LAMBDA)
    _ispisi_rezultate(rezultat["rezultati"])
    _ispisi_konacni_rezultat(rezultat)
    return rezultat


if __name__ == "__main__":
    freeze_support()
    main()

