# P1, seme 44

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
| P1 | 44 | 1 x 1 | 0.9311 | 0.0248 | 1000 | 1000 | 0 | 4 | 0.15325560 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 2.00 | 1000 | 1000 | 18 | 0.4636 | 0.0248 | 0 | 0 | 0 | 0 | 4 |

Broj tudjih tacaka odnosi se na konacnu lokalnu arhivu i prvobitno poreklo prihvacene kopije.

## Rasponi ocena objedinjene arhive

| Kriterijum | Minimum | Maksimum | Raspon |
| --- | --- | --- | --- |
| 1 | 1.80000000 | 2.56000000 | 0.76000000 |
| 2 | 1.78000000 | 4.68000000 | 2.90000000 |
| 3 | 1.52000000 | 2.40000000 | 0.88000000 |

## Konacna objedinjena Pareto arhiva

| Sekvenca | Ocena 1 | Ocena 2 | Ocena 3 |
| --- | --- | --- | --- |
| TEIYQAGSFPCNGVEGFNCYFPLQSYGFQPTN | 2.10000000 | 4.68000000 | 1.52000000 |
| TEIYQAGSTPCNGVEGFNCYNPLHSYGFQPTY | 1.97000000 | 2.22000000 | 1.79000000 |
| TEIYQAGSTPCNGVLGFNCYNPLHSYGFQPTY | 2.56000000 | 1.78000000 | 2.40000000 |
| TEVYQAGSTPCNGVVGFNCYFPLQSYGFQPTY | 1.80000000 | 3.62000000 | 2.07000000 |
