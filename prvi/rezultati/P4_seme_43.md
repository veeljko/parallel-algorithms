# P4, seme 43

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
  "REZIM_LAMBDA": "razlicite",
  "SEME": 43,
  "TIMEOUT_PROCESA": 3600,
  "ALFABET": "ACDEFGHIKLMNPQRSTVWY",
  "POCETNA_SEKVENCA": "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"
}
```

## Zbirni rezultat

| Run | Seme | P x T | Ukupno [s] | Prosek iteracije [s] | Zavrseno | Razlicitih sekvenci | Ponovljenih evaluacija | Arhiva | Hipervolumen | Potpun |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 43 | 4 x 1 | 1.2466 | 0.0491 | 1000 | 987 | 13 | 1 | 1.33100000 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.50 | 250 | 250 | 3 | 0.1991 | 0.0502 | 3 | 1 | 1 | 1 | 1 |
| 1 | 1.50 | 250 | 250 | 3 | 0.2042 | 0.0482 | 3 | 2 | 1 | 1 | 1 |
| 2 | 2.50 | 250 | 250 | 3 | 0.1934 | 0.0496 | 4 | 2 | 2 | 1 | 1 |
| 3 | 3.50 | 250 | 250 | 3 | 0.1913 | 0.0485 | 3 | 3 | 1 | 0 | 1 |

Broj tudjih tacaka odnosi se na konacnu lokalnu arhivu i prvobitno poreklo prihvacene kopije.

## Rasponi ocena objedinjene arhive

| Kriterijum | Minimum | Maksimum | Raspon |
| --- | --- | --- | --- |
| 1 | 4.50000000 | 4.50000000 | 0.00000000 |
| 2 | 9.00000000 | 9.00000000 | 0.00000000 |
| 3 | 3.00000000 | 3.00000000 | 0.00000000 |

## Konacna objedinjena Pareto arhiva

| Sekvenca | Ocena 1 | Ocena 2 | Ocena 3 |
| --- | --- | --- | --- |
| TEIYQAGSKPCNGVEGFNCYFPLQSYGFQPTN | 4.50000000 | 9.00000000 | 3.00000000 |
