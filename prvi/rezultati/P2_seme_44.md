# P2, seme 44

Ovo su stvarno zabelezene vrednosti; vremena ne ukljucuju ovaj izvoz.

## Parametri

```json
{
  "B": 1000,
  "N": 100,
  "K": 3,
  "M": 50,
  "G": 100,
  "T": 4,
  "P": 1,
  "K_RAZMENA": 3,
  "E": 1,
  "TOPOLOGIJA": "prsten",
  "LAM": 2.0,
  "LAM_MIN": 0.5,
  "LAM_MAX": 3.5,
  "REZIM_LAMBDA": "iste",
  "SEME": 44,
  "TIMEOUT_PROCESA": 3600,
  "ALFABET": "ACDEFGHIKLMNPQRSTVWY",
  "POCETNA_SEKVENCA": "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"
}
```

## Zbirni rezultat

| Run | Seme | P x T | Ukupno [s] | Prosek iteracije [s] | Zavrseno | Razlicitih sekvenci | Ponovljenih evaluacija | Arhiva | Hipervolumen | Potpun |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P2 | 44 | 1 x 4 | 1.1178 | 0.0295 | 1000 | 1000 | 0 | 1 | 1.33100000 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 2.00 | 1000 | 1000 | 18 | 0.5496 | 0.0295 | 0 | 0 | 0 | 0 | 1 |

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
