# P6, seme 44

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
  "E": 2,
  "TOPOLOGIJA": "prsten",
  "LAM": 2.0,
  "LAM_MIN": 0.5,
  "LAM_MAX": 3.5,
  "REZIM_LAMBDA": "razlicite",
  "SEME": 44,
  "TIMEOUT_PROCESA": 3600,
  "ALFABET": "ACDEFGHIKLMNPQRSTVWY",
  "POCETNA_SEKVENCA": "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"
}
```

## Zbirni rezultat

| Run | Seme | P x T | Ukupno [s] | Prosek iteracije [s] | Zavrseno | Razlicitih sekvenci | Ponovljenih evaluacija | Arhiva | Hipervolumen | Potpun |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P6 | 44 | 4 x 1 | 1.0213 | 0.0487 | 1000 | 986 | 14 | 1 | 0.14547626 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.50 | 250 | 250 | 3 | 0.1789 | 0.0482 | 1 | 0 | 0 | 0 | 1 |
| 1 | 1.50 | 250 | 250 | 3 | 0.1808 | 0.0474 | 2 | 1 | 1 | 1 | 1 |
| 2 | 2.50 | 250 | 250 | 3 | 0.1900 | 0.0500 | 1 | 2 | 1 | 0 | 1 |
| 3 | 3.50 | 250 | 250 | 3 | 0.1912 | 0.0492 | 1 | 1 | 1 | 1 | 1 |

Broj tudjih tacaka odnosi se na konacnu lokalnu arhivu i prvobitno poreklo prihvacene kopije.

## Rasponi ocena objedinjene arhive

| Kriterijum | Minimum | Maksimum | Raspon |
| --- | --- | --- | --- |
| 1 | 2.46000000 | 2.46000000 | 0.00000000 |
| 2 | 5.19000000 | 5.19000000 | 0.00000000 |
| 3 | 1.72000000 | 1.72000000 | 0.00000000 |

## Konacna objedinjena Pareto arhiva

| Sekvenca | Ocena 1 | Ocena 2 | Ocena 3 |
| --- | --- | --- | --- |
| TEIYQAGSRPCNNVEGFNCYFPLQSYGFQPTN | 2.46000000 | 5.19000000 | 1.72000000 |
