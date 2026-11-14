# Prvi projekat: paralelna visekriterijumska pretraga

Program trazi Pareto nedominirane sekvence prema tri ocene koje se maksimizuju. Projektni `oceni.py` koristi se kao crna kutija. Njegov izvorni kod i prateci podaci nisu menjani.

## Pokretanje

Komande su za PowerShell iz ovog direktorijuma. Prilozena kampanja koristi Python 3.12.8 i NumPy 2.2.1; `requirements.txt` fiksira tu verziju NumPy-ja.

```powershell
py -m pip install -r requirements.txt
$env:ENV_FAJL = ".env.jedna_nit"
py -B main.py
```

Prilozeni profili:

| Fajl | P | T | Namena |
| --- | --- | --- | --- |
| [.env.jedna_nit](.env.jedna_nit) | 1 | 1 | Jednonitna pretraga |
| [.env.vise_niti](.env.vise_niti) | 1 | 4 | Jedan proces sa vise niti |
| [.env.vise_procesa](.env.vise_procesa) | 4 | 1 | Razmena po prstenu, razlicite lambda vrednosti |

Za sopstvenu konfiguraciju moze se kopirati `.env.example` u `.env`. Bez `ENV_FAJL` cita se `.env`. Relativan naziv profila racuna se od ovog direktorijuma, nezavisno od radnog direktorijuma pozivaoca. Sistemske promenljive imaju prednost nad fajlom.

```powershell
$env:ENV_FAJL = ".env.vise_procesa"
$env:TOPOLOGIJA = "svi_svima"
py -B main.py
Remove-Item Env:TOPOLOGIJA
```

Ako je `G` izostavljen, koristi se 100. Neispravan eksplicitni G se prijavljuje kao greska.

## Parametri

| Env kljuc | Znacenje |
| --- | --- |
| B | Ukupan limit zapocetih evaluacija svih radnika, ukljucujuci pocetne populacije |
| N | Velicina lokalne populacije |
| K | Najvise promena pocetnog mutanta; malo k iz postavke |
| M | Broj novih lokalno ocenjenih kandidata po iteraciji |
| T | Broj radnih niti, isti i za Pareto thread pool |
| P | Broj procesa pretrage |
| G | Uzastopni duplikati do prekida; podrazumevano 100 |
| LAM | Poasonov parametar za rezim `iste` |
| LAM_MIN, LAM_MAX | Krajevi linearne raspodele lambda vrednosti po ID-u |
| REZIM_LAMBDA | `iste`, `razlicite` ili `poredjenje` |
| K_RAZMENA | Najvise kandidata po susedu; veliko K iz postavke; 0 iskljucuje slanje |
| E | Slanje posle svake E-te zavrsene lokalne iteracije |
| TOPOLOGIJA | `prsten` ili `svi_svima` |
| SEME | Zajednicko pocetno seme za izdvajanje lokalnih slucajnih tokova |
| TIMEOUT_PROCESA | Limit od starta radnika do prijema cele zavrsne poruke, u sekundama |
| ALFABET | Skup dozvoljenih znakova |

Broj niti T oznacava niti koje obradjuju pretragu. Glavna nit radnika azurira podatke, a koordinator ima dodatne I/O niti. U viseprocesnom slucaju lokalni budzet je B/P; za obaveznu kampanju B mora biti deljiv sa 4 i bar 4*N.

## Algoritam i strukture

- `populacija` i `pareto_arhiva` su liste jedinstvenih sekvenci. `evidencija` je recnik sekvenca -> tri ocene, sa `None` kao rezervacijom u toku evaluacije.
- Recnik `rangovi` cuva rang od 1, a `razudjenosti` meru iz poslednjeg rangiranja. Obradjuju se svi slojevi, ukljucujuci pocetnu populaciju i slojeve koji ne ulaze u novu populaciju.
- Pocetna populacija sadrzi pocetnu sekvencu i N-1 jedinstvenih mutanata sa 1..k promena. Sve evaluacije ulaze u budzet.
- Roditelji se biraju ravnomerno bez ponavljanja. Ukrstanje ima jednu unutrasnju tacku preseka. Poisson(lambda) razlicitih pozicija menja se drugim znakovima; broj promena ogranicen je duzinom.
- A dominira B ako je bar jednak po sva tri kriterijuma i strogo bolji po jednom. Jednake ocene razlicitih sekvenci ostaju u arhivi.
- Slojevi se izdvajaju topoloskim postupkom nakon parnih poredjenja. Razudjenost je zbir normalizovanih susednih razlika; krajevi imaju beskonacnu meru, a kriterijumi sa nultim rasponom se preskacu.
- Populacija se popunjava rang po rang, uz vecu razudjenost za sloj koji samo delimicno staje. Ceo prvi sloj postaje arhiva.

## Niti i sinhronizacija

`generisanje_kandidata.py` sadrzi radnu petlju. Kratak mutex stiti proveru duplikata, rezervaciju mesta u M i budzetu, brojac G i upis rezultata. Generisanje i evaluator izvrsavaju se van mutexa. Nit odmah nastavlja kada zavrsi svoj kandidat.

Kandidat se rezervise sa `None` pre evaluacije; istovremeni duplikat se odbacuje. Broj zapocetih evaluacija trosi B, a zaseban brojac zavrsenih raste tek nakon dobijanja i upisa sve tri ocene.

Populacija i arhiva se ne menjaju dok niti rade. Posle cekanja svih poslova glavna nit radnika azurira populaciju. Za Pareto poredjenja pravi se zaseban `ThreadPoolExecutor` sa istim T. Broj dominatora stiti se mutexom po sekvenci. Formiranje slojeva, razudjenost i izbor ostaju u glavnoj niti radnika.

G je lokalno deljen medju nitima jednog radnika: duplikat ga povecava, nov lokalni kandidat resetuje. Dostizanje G ili B zaustavlja dalje rezervacije. Vec zapocete evaluacije se dovrsavaju i ulaze u poslednje azuriranje.

## Procesi i slucajnost

Koristi se `spawn`. Svaki proces ima svoje promenljive, populaciju, arhivu, evidenciju i brojac G. `SeedSequence(SEME).spawn(P)` priprema zasebna semena; radnik pravi jedan NumPy generator koji dele njegove niti.

U rezimu `razlicite`, lambda se linearno rasporedjuje od LAM_MIN do LAM_MAX. Pri podrazumevanim granicama za P=4 to je 0.5, 1.5, 2.5, 3.5; prosek je isti kao referentnih 2.0. Jedan proces koristi LAM. Isto seme ne garantuje identicne rezultate kada se promeni broj niti ili redosled pristizanja poruka.

## Protokol razmene

Koordinator pravi jedan `multiprocessing.Queue` po radniku, iz istog spawn konteksta. Radnik cita samo svoje sanduce na pocetku iteracije pomocu `get_nowait()`, do `Empty`. Nema globalne barijere.

Poruka kandidata:

```python
{
    "tip": "kandidati",
    "posiljalac": 0,
    "kandidati": [("ACDE", (1.0, 2.0, 3.0))],
    "poreklo": {"ACDE": 0},
}
```

Slanje je posle svake E-te zavrsene iteracije, iz nove arhive. Bira se do K_RAZMENA kandidata sa najvecom razudjenoscu; iz male arhive salju se svi. Slanje ne uklanja kandidate. U prstenu i salje (i+1)%P; kod svi-svima salje svim ostalim procesima.

Poznata sekvenca, ukljucujuci rezervisanu, se odbacuje. Nova se upisuje sa primljenim ocenama bez evaluacije, trosenja budzeta, ubrajanja u M ili resetovanja G. Ucestvuje u azuriranju na kraju te iteracije, a ne menja roditeljsku populaciju usred prikupljanja.

Koordinator zavrsetak radnika javlja kontrolnom porukom `{"tip": "zavrsen", "proces_id": i}`. Radnici azuriraju lokalne oznake aktivnosti tek pri sledecem prijemu. Nema deljenog niza statusa. Dok informacija putuje, jos mogu biti poslate poruke zavrsenom primaocu; njegovo sanduce prazni pomocna nit koordinatora i odbacuje te poruke.

Brojevi poslatih/primljenih kopija obuhvataju duplikate; broj prihvacenih novih meri se zasebno. Kontrolne poruke ne ulaze u ove brojeve. Poreklo se prenosi nepromenjeno i kroz posrednika. Ako je radnik istu sekvencu vec sam ocenio, kasnija poruka ne menja njegovo lokalno poreklo.

## Zavrsni rezultati i greske

Svaki radnik salje jednu zavrsnu poruku sa arhivom i statistikama kroz svoj jednosmerni `Pipe`. Poruke su pogodne za arhive promenljive velicine i izbegavaju upravljanje zajednickim blokovima memorije.

Posebna citacka nit po Pipe-u dozvoljava koordinatoru da prati rokove dok je `recv()` blokiran. EOF, izuzetak i timeout postaju zapisi o gresci; ostali radnici nastavljaju. Posle prijema rezultata koordinator prazni zavrseno sanduce, a radnike spaja tek kada su rezultati prikupljeni. Svi join pozivi imaju ogranicenje; po potrebi se radnik prekida. Na izlasku se zatvaraju kanali i pomocne niti.

Glavni proces spaja dostupne arhive, deduplikuje po sekvenci i filtrira istom funkcijom dominacije. Nepotpun rezultat jasno je oznacen; nepoznat broj evaluacija neuspelog radnika ne predstavlja se kao poznata nula.

## Provere i kampanja merenja

```powershell
py -B test_projekat.py
py -B pokreni_merenja.py --semena 42 43 44 --niti 4 --e 1 --e-p6 2
```

Testovi koriste zamenski deterministicki evaluator. Obuhvataju osnovni algoritam, sve slojeve i mere, konkurentne rezervacije i brojenje, mali budzet, G, obe topologije, prihvatanje i poreklo kandidata, kontrolne poruke, zavrsenog primaoca, pad/timeout, globalno spajanje i poznate vrednosti hipervolumena. Izvoz se proverava i na kontrolisanom skupu od 18 rezultata.

Kampanja koristi stvarni projektni evaluator. Parametre B, N, k, M, K i lambda granice uzima iz izabranog env fajla. Automatski postavlja:

| Run | P x T | lambda | Topologija | E |
| --- | --- | --- | --- | --- |
| P1 | 1 x 1 | ista | bez suseda | 1 |
| P2 | 1 x 4 | ista | bez suseda | 1 |
| P3 | 4 x 1 | iste | prsten | 1 |
| P4 | 4 x 1 | razlicite | prsten | 1 |
| P5 | 4 x 1 | razlicite | svi-svima | 1 |
| P6 | 4 x 1 | razlicite | prsten | 2 |

Vrednosti za P2 i E mogu se promeniti navedenim argumentima. Runner prvo ponavlja testove, zatim pokrece 18 zasebnih interpretera i cuva rezultate posle svakog pokretanja. Postojeci rezultati istog imena se prepisuju. Poredenja se racunaju po istom semenu, zatim se prikazuju sredina i uzoracka standardna devijacija.

Za ponovno generisanje izvestaja bez novih evaluacija:

```powershell
py -B pokreni_merenja.py --samo-izvestaj
```

## Sta je sacuvano

- [IZVESTAJ.md](IZVESTAJ.md): metod, okruzenje, svih 18 pokretanja, agregati i poredjenja P2/P1, P3/P2, P4/P3, P5/P4 i P6/P4.
- [rezultati/README.md](rezultati/README.md): indeks pojedinacnih arhiva i tabela.
- `P*_seme_*.md` i `.json`: parametri, finalne arhive sa ocenama, rasponi, HV i podaci svakog procesa; JSON sadrzi i lokalne arhive, poreklo i sva vremena iteracija.
- `rezime.csv`, `procesi.csv`: pregledne tabele.
- `manifest.json`: okruzenje, konfiguracije, semena, zajednicka skala HV i SHA-256 implementacije. Izvorni evaluator se ne otvara radi hash-a.
- `kalibracija.json`: odvojena serijska provera 200 razlicitih mutanata posle uvoza stvarnog evaluatora; nije deo budzeta P1-P6.
- `provere.json`, `provere.log`: dokaz izvedenih testova; `.log` po pokretanju cuva njegov izlaz.
- [provera_podataka.json](rezultati/provera_podataka.json): jednokratna zavrsna provera prilozene kampanje, vezana za SHA-256 njenog manifesta; pri novoj kampanji ova potvrda vise ne vazi.

## Okruzenje prilozenih merenja

| Stavka | Vrednost |
| --- | --- |
| Procesor | 12th Gen Intel Core i5-1235U |
| Fizicka / logicka jezgra | 10 / 12 |
| Sistem | Windows 11, AMD64 |
| Python | 3.12.8 |
| NumPy | 2.2.1 |

Precizne definicije vremena, granice normalizacije i ogranicenja zakljucaka navedeni su u izvestaju. Tri semena daju opisne rezultate; veci HV ili ubrzanje nisu unapred pretpostavljeni.
