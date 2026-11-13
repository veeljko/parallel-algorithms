from concurrent.futures import ThreadPoolExecutor
from math import comb, inf, isfinite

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
stanje = StanjeGenerisanja()
evidencija = stanje.evidencija

pocetna_sekvenca: str = "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"


class NemaNovihKandidata(RuntimeError):
    """Zadati broj uzastopnih pokusaja dao je samo poznate sekvence."""


def generisi_populaciju(n: int, k: int) -> list[str]:
    """Vrati pocetnu sekvencu i n-1 razlicitih mutanata te sekvence."""
    if n < 1:
        raise ValueError("n mora biti pozitivan.")
    if not 1 <= k <= len(pocetna_sekvenca):
        raise ValueError("k mora biti izmedju 1 i duzine pocetne sekvence.")
    if any(znak not in alfabet for znak in pocetna_sekvenca):
        raise ValueError("Pocetna sekvenca sadrzi znak van alfabeta.")

    # Provera sprecava beskrajno trazenje ako nema dovoljno mutanata.
    broj_mogucih = 1 + sum(
        comb(len(pocetna_sekvenca), broj) * (len(alfabet) - 1) ** broj
        for broj in range(1, k + 1)
    )
    if n > broj_mogucih:
        raise ValueError("Za zadato k ne postoji dovoljno razlicitih sekvenci.")

    sekvence = [pocetna_sekvenca]
    vidjene = {pocetna_sekvenca}
    while len(sekvence) < n:
        mutant = mutiraj_sekvencu(pocetna_sekvenca, k)
        if mutant in vidjene:
            continue
        vidjene.add(mutant)
        sekvence.append(mutant)
    return sekvence


def __init__(k: int, n: int) -> list[str]:
    """Inicijalizuj populaciju velicine n i kesiraj njene ocene."""
    populacija[:] = generisi_populaciju(n, k)
    oceni_sekvence(populacija, stanje)
    return populacija


def dominira(
    ocene_a: tuple[float, float, float],
    ocene_b: tuple[float, float, float],
) -> bool:
    """Sva tri kriterijuma se maksimizuju; jednake ocene ne dominiraju."""
    return all(a >= b for a, b in zip(ocene_a, ocene_b)) and any(
        a > b for a, b in zip(ocene_a, ocene_b)
    )


def rangiraj_sekvence(sekvence: list[str]) -> list[list[str]]:
    """Vrati Pareto slojeve bez duplikata i sekvenci koje su jos u obradi."""
    kandidati = list(dict.fromkeys(sekvence))
    oceni_sekvence(kandidati, stanje)
    kandidati = [s for s in kandidati if evidencija[s] is not None]
    dominirani: dict[str, list[str]] = {s: [] for s in kandidati}
    broj_dominatora = {s: 0 for s in kandidati}

    for i, a in enumerate(kandidati):
        for b in kandidati[i + 1:]:
            if dominira(evidencija[a], evidencija[b]):
                dominirani[a].append(b)
                broj_dominatora[b] += 1
            elif dominira(evidencija[b], evidencija[a]):
                dominirani[b].append(a)
                broj_dominatora[a] += 1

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
    """Sortiraj sloj po razudjenosti, preskacuci sekvence jos u obradi."""
    kandidati = list(dict.fromkeys(sekvence))
    oceni_sekvence(kandidati, stanje)
    kandidati = [s for s in kandidati if evidencija[s] is not None]
    if len(kandidati) <= 2:
        # Svi kandidati su krajnji i imaju beskonacnu meru.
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

    return sorted(kandidati, key=lambda s: razudjenost[s], reverse=True)


def azuriraj(novi_kandidati: list[str]) -> None:
    """Azuriraj populaciju iste velicine N i sacuvaj ceo prvi sloj u arhivi."""
    n = len(populacija)
    if n == 0:
        raise ValueError("Najpre inicijalizuj populaciju.")

    kandidati = list(dict.fromkeys(populacija + pareto_arhiva + novi_kandidati))
    if any(evidencija.get(s) is None for s in kandidati):
        raise ValueError("Svi kandidati za azuriranje moraju biti ocenjeni.")
    slojevi = rangiraj_sekvence(kandidati)
    nova_populacija: list[str] = []
    for sloj in slojevi:
        preostalo = n - len(nova_populacija)
        if len(sloj) <= preostalo:
            nova_populacija.extend(sloj)
        else:
            nova_populacija.extend(mera_razudjenosti(sloj)[:preostalo])
        if len(nova_populacija) == n:
            break

    if len(nova_populacija) != n:
        raise ValueError("Nema dovoljno razlicitih ocenjenih kandidata za populaciju.")
    pareto_arhiva[:] = slojevi[0]
    populacija[:] = nova_populacija

def next_iteracija(
    m: int,
    lam: float = 2.0,
    budzet_evaluacija: int | None = None,
    g: int = 100,
    broj_niti: int = 1,
) -> list[str]:
    """Prikupi m novih ocenjenih kandidata, pa azuriraj populaciju i arhivu.

    Tokom generisanja koristi se nepromenjena trenutna populacija.
    Budzet je ukupan broj poziva ocenjivaca, ukljucujuci pocetnu populaciju.
    Posle g uzastopnih duplikata ili trosenja budzeta zavrsava se ranije.
    Vracena lista sadrzi nove kandidate; duzina manja od m oznacava da je
    dostignut neki od uslova zaustavljanja.
    """
    if m < 1:
        raise ValueError("m mora biti pozitivan.")
    if g < 1:
        raise ValueError("g mora biti pozitivan.")
    if broj_niti < 1:
        raise ValueError("Broj niti mora biti pozitivan.")
    if not isfinite(lam) or lam < 0:
        raise ValueError("Parametar lam mora biti konacan i nenegativan.")
    if budzet_evaluacija is not None and budzet_evaluacija < 0:
        raise ValueError("Budzet evaluacija mora biti nenegativan.")
    if not populacija:
        raise ValueError("Najpre inicijalizuj populaciju.")

    with stanje.mutex:
        stanje.max_broj_evaluacija = budzet_evaluacija
        stanje.maks_pokusaja = g

    novi_kandidati: list[str] = []
    with ThreadPoolExecutor(max_workers=broj_niti) as executor:
        poslovi = [
            executor.submit(
                generisi_novog_kandidata, populacija, novi_kandidati, m, stanje, lam
            )
            for _ in range(broj_niti)
        ]
        for posao in poslovi:
            posao.result()

    # Sve zapocete evaluacije su zavrsene, pa nema None ocena u ovom skupu.
    azuriraj(novi_kandidati)
    return novi_kandidati


def optimizuj(
    n: int,
    k: int,
    m: int,
    budzet_evaluacija: int,
    lam: float = 2.0,
    g: int = 100,
    broj_niti: int = 1,
) -> dict[str, tuple[float, float, float]]:
    """Pokreni novu optimizaciju i vrati Pareto arhivu sa njenim ocenama.

    Budzet obuhvata sve pozive oceni, ukljucujuci n pocetnih kandidata,
    pa mora biti bar n. Duplikati se ne ocenjuju i ne trose budzet.
    Pretraga se zavrsava kada se potrosi budzet ili g uzastopnih pokusaja
    generisanja daje samo poznate sekvence. Novi kandidat resetuje taj niz.

    Svaki poziv zapocinje nov eksperiment: evidencija, arhiva i brojac se
    prazne jednom na pocetku, a zatim zadrzavaju kroz sve iteracije.
    Postojeci NumPy generator se ne kreira ponovo.
    """
    if n < 2:
        raise ValueError("Za izbor dva razlicita roditelja n mora biti bar 2.")
    if m < 1:
        raise ValueError("m mora biti pozitivan.")
    if g < 1:
        raise ValueError("g mora biti pozitivan.")
    if broj_niti < 1:
        raise ValueError("Broj niti mora biti pozitivan.")
    if not isfinite(lam) or lam < 0:
        raise ValueError("Parametar lam mora biti konacan i nenegativan.")
    if budzet_evaluacija < n:
        raise ValueError("Budzet mora pokriti svih n kandidata pocetne populacije.")

    pocetna_populacija = generisi_populaciju(n, k)
    evidencija.clear()
    pareto_arhiva.clear()
    stanje.broj_evaluacija = 0
    stanje.max_broj_evaluacija = budzet_evaluacija
    stanje.maks_pokusaja = g
    stanje.pokusaji_count = 0
    stanje.zaustavi.clear()
    populacija[:] = pocetna_populacija
    oceni_sekvence(populacija, stanje)
    pareto_arhiva[:] = rangiraj_sekvence(populacija)[0]

    while stanje.broj_evaluacija < stanje.max_broj_evaluacija and not stanje.zaustavi.is_set():
        novi_kandidati = next_iteracija(
            m=m, lam=lam, budzet_evaluacija=budzet_evaluacija, g=g,
            broj_niti=broj_niti,
        )
        if len(novi_kandidati) < m:
            # Iteracija je vec sacuvala sve do tada ocenjene kandidate.
            break

    rezultat: dict[str, tuple[float, float, float]] = {}
    for sekvenca in pareto_arhiva:
        ocene = evidencija[sekvenca]
        if ocene is not None:
            rezultat[sekvenca] = ocene
    return rezultat


def main(
    n: int = 100,
    k: int = 3,
    m: int = 50,
    budzet_evaluacija: int = 1000,
    lam: float = 2.0,
    g: int = 100,
    broj_niti: int = 1,
) -> dict[str, tuple[float, float, float]]:
    """Pokreni optimizaciju, ispisi rezultate i vrati ocenjena Pareto resenja."""
    rezultat = optimizuj(
        n=n,
        k=k,
        m=m,
        budzet_evaluacija=budzet_evaluacija,
        lam=lam,
        g=g,
        broj_niti=broj_niti,
    )

    print(f"Broj evaluacija: {stanje.broj_evaluacija}")
    print(f"Velicina populacije: {len(populacija)}")
    print(f"Broj resenja u Pareto arhivi: {len(rezultat)}")
    for sekvenca, ocene in rezultat.items():
        print(f"{sekvenca}: {ocene}")

    return rezultat


if __name__ == "__main__":
    main()

