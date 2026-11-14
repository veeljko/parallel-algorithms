# Izvestaj: paralelna visekriterijumska pretraga

## Okruzenje i metod merenja

- Procesor: 12th Gen Intel(R) Core(TM) i5-1235U; fizickih jezgara: 10; logickih: 12.
- Sistem: Windows 11 (AMD64); Python 3.12.8; NumPy 2.2.1.
- Pocetak kampanje (UTC): 2026-11-14T21:50:12.951397+00:00.
- B=1000, N=100, k=3, M=50, K razmene=3, G=100.
- Ista tri semena: 42, 43, 44. Jedno pokretanje po semenu i konfiguraciji; sacuvano 18 od planiranih 18.
- Svako pokretanje pocinje u novom interpreteru. Nema zagrevanja unutar merenih radnika niti biranja najboljeg vremena. Pre kampanje je izvedena odvojena kalibracija u drugom interpreteru, koja moze uticati na OS kes.
- Zidno ukupno vreme obuhvata pokretanje radnika, pocetnu populaciju, pretragu, razmenu, prikupljanje, gasenje i spajanje arhiva.
- Vreme radnika meri se od ulaska u _radnik do pripreme zavrsne poruke; ne ukljucuje pokretanje njegovog interpretera ni slanje zavrsnog Pipe paketa.
- Iteracija se meri od pocetka prijema do zavrsenog azuriranja i zakazivanja slanja; racuna se i poslednja delimicna iteracija.
- Prosek iteracije u zbirnoj tabeli je zbir vremena svih lokalnih iteracija podeljen njihovim ukupnim brojem.
- Racunanje hipervolumena, tabelarni ispis i cuvanje fajlova su posle tajmera. Inicijalizacija evaluatora pripada radu/startu radnika; njegov eventualni interni ispis nije posebno oduziman.
- Broj procesa P oznacava radnike pretrage; koordinator i njegove pomocne citacke niti su dodatni trosak.

## Konfiguracije

| Run | P x T | lambda | Topologija | E |
| --- | --- | --- | --- | --- |
| P1 | 1 x 1 | iste | prsten | 1 |
| P2 | 1 x 4 | iste | prsten | 1 |
| P3 | 4 x 1 | iste | prsten | 1 |
| P4 | 4 x 1 | razlicite | prsten | 1 |
| P5 | 4 x 1 | razlicite | svi_svima | 1 |
| P6 | 4 x 1 | razlicite | prsten | 2 |

Jednake lambda=2.0; razlicite lambda su linearno rasporedjene od 0.5 do 3.5 (za P=4: 0.5, 1.5, 2.5, 3.5 pri podrazumevanim granicama).

## Kvalitet i definicije brojaca

Fiksne granice normalizacije cele kampanje: lo=(1.0, 1.2, 1.0), hi=(4.5, 9.0, 3.0). Referentna tacka: (-0.1, -0.1, -0.1).
Granice su dobijene iz svih konacnih lokalnih i globalnih arhiva ove kampanje, zatim su iste upotrebljene za svih 18 rezultata. Konstantan kriterijum dobija hi=lo+1. Nema normalizacije zasebno po pokretanju. Za poredenje nove kampanje treba zadrzati istu skalu ili ponovo obraditi oba skupa zajedno.
Hipervolumen je tacna unija dominiranih kvadara za maksimizaciju, prema algoritmu iz postavke. Veca arhiva sama po sebi nije dokaz boljeg kvaliteta.
Poslato/primljeno kopija meri komunikaciju, ukljucujuci duplikate. Prihvaceno novih broji samo do tada nepoznate primljene sekvence. Poreklo se prenosi i pri prosledjivanju; poznata sekvenca ne menja vec utvrdeno lokalno poreklo. Tudje tacke broje se u konacnoj arhivi svakog radnika, ne u celoj evidenciji.

Razlicitih evaluiranih sekvenci broji uniju lokalno evaluiranih sekvenci svih radnika, bez migranata. Ponovljene evaluacije su razlika izmedju ukupnog broja poziva i te unije; to su stvarni ponovljeni pozivi preko procesa, ne ponovljene ocene unutar jednog procesa.

## Rezultati pojedinacnih pokretanja

| Run | Seme | P x T | Ukupno [s] | Prosek iteracije [s] | Zavrseno | Razlicitih sekvenci | Ponovljenih evaluacija | Arhiva | Hipervolumen | Potpun |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | 42 | 1 x 1 | 0.9038 | 0.0241 | 1000 | 1000 | 0 | 1 | 0.53991667 | da |
| P1 | 43 | 1 x 1 | 0.8950 | 0.0251 | 1000 | 1000 | 0 | 1 | 1.33100000 | da |
| P1 | 44 | 1 x 1 | 0.9311 | 0.0248 | 1000 | 1000 | 0 | 4 | 0.15325560 | da |
| P2 | 42 | 1 x 4 | 1.0931 | 0.0353 | 1000 | 1000 | 0 | 1 | 0.44769758 | da |
| P2 | 43 | 1 x 4 | 0.9388 | 0.0275 | 1000 | 1000 | 0 | 1 | 1.33100000 | da |
| P2 | 44 | 1 x 4 | 1.1178 | 0.0295 | 1000 | 1000 | 0 | 1 | 1.33100000 | da |
| P3 | 42 | 4 x 1 | 0.8788 | 0.0484 | 1000 | 985 | 15 | 1 | 0.44769758 | da |
| P3 | 43 | 4 x 1 | 0.8353 | 0.0402 | 1000 | 985 | 15 | 1 | 1.33100000 | da |
| P3 | 44 | 4 x 1 | 1.1510 | 0.0547 | 1000 | 983 | 17 | 1 | 0.14547626 | da |
| P4 | 42 | 4 x 1 | 1.0614 | 0.0505 | 1000 | 981 | 19 | 1 | 0.44769758 | da |
| P4 | 43 | 4 x 1 | 1.2466 | 0.0491 | 1000 | 987 | 13 | 1 | 1.33100000 | da |
| P4 | 44 | 4 x 1 | 0.9958 | 0.0487 | 1000 | 984 | 16 | 1 | 0.14547626 | da |
| P5 | 42 | 4 x 1 | 0.9454 | 0.0519 | 1000 | 979 | 21 | 1 | 0.44769758 | da |
| P5 | 43 | 4 x 1 | 1.0469 | 0.0490 | 1000 | 986 | 14 | 1 | 1.33100000 | da |
| P5 | 44 | 4 x 1 | 0.9188 | 0.0465 | 1000 | 983 | 17 | 1 | 0.14547626 | da |
| P6 | 42 | 4 x 1 | 0.9085 | 0.0401 | 1000 | 981 | 19 | 1 | 0.44769758 | da |
| P6 | 43 | 4 x 1 | 0.8600 | 0.0547 | 1000 | 985 | 15 | 1 | 1.33100000 | da |
| P6 | 44 | 4 x 1 | 1.0213 | 0.0487 | 1000 | 986 | 14 | 1 | 0.14547626 | da |

Pune arhive, rasponi svih ocena i podaci po procesu su u [rezultati/README.md](rezultati/README.md).

## Pregled po konfiguraciji

| Run | n | Vreme [s], sredina +/- SD | HV, sredina +/- SD | Velicina arhive, sredina +/- SD |
| --- | --- | --- | --- | --- |
| P1 | 3 | 0.9100 +/- 0.0188 | 0.6747 +/- 0.6003 | 2.0000 +/- 1.7321 |
| P2 | 3 | 1.0499 +/- 0.0970 | 1.0366 +/- 0.5100 | 1.0000 +/- 0.0000 |
| P3 | 3 | 0.9550 +/- 0.1711 | 0.6414 +/- 0.6160 | 1.0000 +/- 0.0000 |
| P4 | 3 | 1.1013 +/- 0.1301 | 0.6414 +/- 0.6160 | 1.0000 +/- 0.0000 |
| P5 | 3 | 0.9704 +/- 0.0676 | 0.6414 +/- 0.6160 | 1.0000 +/- 0.0000 |
| P6 | 3 | 0.9299 +/- 0.0828 | 0.6414 +/- 0.6160 | 1.0000 +/- 0.0000 |

SD je uzoracka standardna devijacija preko tri semena, a ne interval pouzdanosti.

## Poredenja

| Poredenje | Parova | Ubrzanje staro/novo | Promena HV novo-staro | Brze | Veci HV |
| --- | --- | --- | --- | --- | --- |
| P2/P1 | 3 | 0.8711 +/- 0.0714 | 0.3618 +/- 0.7081 | 0/3 | 1/3 |
| P3/P2 | 3 | 1.1130 +/- 0.1367 | -0.3952 +/- 0.6845 | 2/3 | 0/3 |
| P4/P3 | 3 | 0.8846 +/- 0.2478 | 0.0000 +/- 0.0000 | 1/3 | 0/3 |
| P5/P4 | 3 | 1.1324 +/- 0.0542 | 0.0000 +/- 0.0000 | 3/3 | 0/3 |
| P6/P4 | 3 | 1.1976 +/- 0.2386 | 0.0000 +/- 0.0000 | 2/3 | 0/3 |

Izmereni nalazi po parovima:

- P2/P1: nova konfiguracija je brza u 0/3 parova i ima veci HV u 1/3; HV je jednak u 1/3 parova. To opisuje ova semena, bez tvrdnje o univerzalnoj prednosti.
- P3/P2: nova konfiguracija je brza u 2/3 parova i ima veci HV u 0/3; HV je jednak u 2/3 parova. To opisuje ova semena, bez tvrdnje o univerzalnoj prednosti.
- P4/P3: nova konfiguracija je brza u 1/3 parova i ima veci HV u 0/3; HV je jednak u 3/3 parova. To opisuje ova semena, bez tvrdnje o univerzalnoj prednosti.
- P5/P4: nova konfiguracija je brza u 3/3 parova i ima veci HV u 0/3; HV je jednak u 3/3 parova. Prosecno je poslato 36.67 prema 13.67 kopija kandidata. To opisuje ova semena, bez tvrdnje o univerzalnoj prednosti.
- P6/P4: nova konfiguracija je brza u 2/3 parova i ima veci HV u 0/3; HV je jednak u 3/3 parova. Prosecno je poslato 4.33 prema 13.67 kopija kandidata. To opisuje ova semena, bez tvrdnje o univerzalnoj prednosti.

## Udeo starta i koordinacije

| Run | Ukupno, sredina [s] | Najduzi radnik, sredina [s] | Razlika, sredina [s] |
| --- | --- | --- | --- |
| P1 | 0.9100 | 0.4625 | 0.4475 |
| P2 | 1.0499 | 0.5727 | 0.4772 |
| P3 | 0.9550 | 0.1963 | 0.7587 |
| P4 | 1.1013 | 0.2057 | 0.8956 |
| P5 | 0.9704 | 0.1974 | 0.7730 |
| P6 | 0.9299 | 0.1871 | 0.7428 |

Razlika ukljucuje start interpretera, razlicite pocetke rada, prikupljanje, gasenje i spajanje. Ona nije izolovana cena same razmene. Velik udeo ove razlike pri malom B ogranicava ostvarivo ukupno ubrzanje.

Odvojena kalibracija stvarnog modula oceni.py: 200 razlicitih serijskih poziva za 0.005201 s, odnosno 38450.4 evaluacija/s na tom uzorku. Uvoz je trajao 0.004891 s.
Ovih 200 dijagnostickih poziva nije deo B nijednog pokretanja. Brzina uzorka moze se razlikovati od okvirnih 200/s iz postavke i od drugih sekvenci; zato se ta okvirna vrednost ne koristi kao dokaz ispravnosti ili ocekivano ubrzanje.

## Tumacenje rezultata

Ubrzanje iznad 1 znaci krace vreme nove konfiguracije. Odnosi i razlike prvo se racunaju po istom semenu, pa se sumiraju.

- **P2/P1:** razlika pokazuje promenu pri vise radnih niti. Podela rada i trosak thread pool-a uticu na vreme, a raspored pristupa zajednickom RNG-u moze promeniti tok kandidata; ovo nije poredjenje identicnih sekvenci.
- **P3/P2:** uvode se cetiri zasebne pretrage, njihovo pokretanje i poruke. Svaka placa N pocetnih evaluacija iz B/P, pa vise procesa menja i strukturu utrosenog budzeta, ne samo brzinu.
- **P4/P3:** budzet, topologija i broj radnika su isti; menjaju se lambda vrednosti. Razlika kvaliteta tumaci se kroz HV preko sva tri semena, uz nedeterministicko vreme dolaska poruka.
- **P5/P4:** svi-svima ima do tri odredista po slanju, a prsten jedno. Broj kopija u procesi.csv pokazuje stvarni trosak, koji zavisi i od velicine arhiva i trenutka zavrsavanja suseda.
- **P6/P4:** veci E smanjuje broj prilika za razmenu. Sa B/P=250, N=100 i M=50 broj lokalnih iteracija je ogranicen, pa je efekat diskretan i ne ocekuje se tacno prepolovljen broj poruka.

## Provere ispravnosti

Automatske provere: 18 testova; uspeh: True. Detalji: [rezultati/provere.json](rezultati/provere.json).
Testovi koriste kontrolisani zamenski evaluator i proveravaju dominaciju, slojeve, razudjenost, generisanje, duplikate, granice M/B, G, nepromenjenu populaciju tokom evaluacija, pocetne i sve naknadne slojeve, poreklo kroz prosledjivanje, obe topologije, zavrseno sanduce, pad/timeout i spajanje prema nezavisnoj proveri. Merenja u tabelama koriste stvarni projektni evaluator.

## Ogranicenja zakljucaka

- Tri semena daju opisni uvid; nema tvrdnje o statistickoj znacajnosti niti dokaza da je neka konfiguracija uvek bolja.
- Cena evaluacija, ponovljene evaluacije iste sekvence u nezavisnim procesima, start interpretera i sinhrono gasenje uticu na zidno vreme. Zato jednaki B ne znaci identican koristan posao.
- Broj zavrsenih evaluacija mora se citati uz rezultat. Prekid zbog G ili greske moze dati manje od B; nepotpuni rezultati su sacuvani ali iskljuceni iz sredina i poredenja.
- Za snaznije zakljucke treba vise semena, veci budzet, vise lokalnih iteracija, ponavljanja i kontrolisan redosled konfiguracija. Temperatura, frekvencija procesora i pozadinski programi nisu fiksirani.
- Kandidati i kontrolna obavestenja o zavrsetku procesa putuju preko Queue; status suseda se saznaje pri sledecem prijemu. Preostale poruke zavrsenim primaocima odbacuje koordinator. Zavrsni rezultati putuju preko zasebnih Pipe veza.
- Izvorni kod evaluatora nije pregledan niti menjan; merenja ga koriste kao crnu kutiju.
