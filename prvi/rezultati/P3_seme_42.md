# P3, seme 42

Ovo su stvarno zabelezene vrednosti; vremena ne ukljucuju ovaj izvoz.

## Parametri

```json
{
  "B": 1000,
  "N": 100,
  "K": 3,
  "M": 50,
  "G": 100,
  "T": 1,
  "P": 4,
  "K_RAZMENA": 3,
  "E": 1,
  "TOPOLOGIJA": "prsten",
  "LAM": 2.0,
  "LAM_MIN": 0.5,
  "LAM_MAX": 3.5,
  "REZIM_LAMBDA": "iste",
  "SEME": 42,
  "TIMEOUT_PROCESA": 3600,
  "ALFABET": "ACDEFGHIKLMNPQRSTVWY",
  "POCETNA_SEKVENCA": "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"
}
```

## Zbirni rezultat

| Run | Seme | P x T | Ukupno [s] | Prosek iteracije [s] | Zavrseno | Razlicitih sekvenci | Ponovljenih evaluacija | Arhiva | Hipervolumen | Potpun |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P3 | 42 | 4 x 1 | 0.8788 | 0.0484 | 1000 | 985 | 15 | 1 | 0.44769758 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 2.00 | 250 | 250 | 3 | 0.2091 | 0.0509 | 3 | 0 | 0 | 0 | 1 |
| 1 | 2.00 | 250 | 250 | 3 | 0.1999 | 0.0490 | 3 | 3 | 1 | 1 | 1 |
| 2 | 2.00 | 250 | 250 | 3 | 0.1898 | 0.0465 | 3 | 1 | 1 | 1 | 1 |
| 3 | 2.00 | 250 | 250 | 3 | 0.1899 | 0.0471 | 3 | 2 | 1 | 0 | 1 |

Broj tudjih tacaka odnosi se na konacnu lokalnu arhivu i prvobitno poreklo prihvacene kopije.

## Rasponi ocena objedinjene arhive

| Kriterijum | Minimum | Maksimum | Raspon |
| --- | --- | --- | --- |
| 1 | 3.29000000 | 3.29000000 | 0.00000000 |
| 2 | 6.85000000 | 6.85000000 | 0.00000000 |
| 3 | 2.24000000 | 2.24000000 | 0.00000000 |

## Konacna objedinjena Pareto arhiva

| Sekvenca | Ocena 1 | Ocena 2 | Ocena 3 |
| --- | --- | --- | --- |
| TEIYQAGSEPCNGVEGFNCYFPLQSYGFQPTN | 3.29000000 | 6.85000000 | 2.24000000 |
