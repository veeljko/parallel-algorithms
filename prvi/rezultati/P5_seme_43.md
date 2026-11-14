# P5, seme 43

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
  "TOPOLOGIJA": "svi_svima",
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
| P5 | 43 | 4 x 1 | 1.0469 | 0.0490 | 1000 | 986 | 14 | 1 | 1.33100000 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.50 | 250 | 250 | 3 | 0.2000 | 0.0527 | 9 | 1 | 1 | 0 | 1 |
| 1 | 1.50 | 250 | 250 | 3 | 0.2079 | 0.0481 | 9 | 4 | 3 | 1 | 1 |
| 2 | 2.50 | 250 | 250 | 3 | 0.1967 | 0.0468 | 9 | 5 | 3 | 1 | 1 |
| 3 | 3.50 | 250 | 250 | 3 | 0.2049 | 0.0484 | 8 | 7 | 2 | 0 | 1 |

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
