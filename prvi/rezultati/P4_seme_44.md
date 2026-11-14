# P4, seme 44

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
  "SEME": 44,
  "TIMEOUT_PROCESA": 3600,
  "ALFABET": "ACDEFGHIKLMNPQRSTVWY",
  "POCETNA_SEKVENCA": "TEIYQAGSTPCNGVEGFNCYFPLQSYGFQPTN"
}
```

## Zbirni rezultat

| Run | Seme | P x T | Ukupno [s] | Prosek iteracije [s] | Zavrseno | Razlicitih sekvenci | Ponovljenih evaluacija | Arhiva | Hipervolumen | Potpun |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 44 | 4 x 1 | 0.9958 | 0.0487 | 1000 | 984 | 16 | 1 | 0.14547626 | da |

## Podaci po procesu

| Proces | lambda | Zapoceto | Zavrseno | Iteracije | Radnik [s] | Prosek iteracije [s] | Poslato kopija | Primljeno kopija | Prihvaceno novih | Tudje tacke u arhivi | Velicina arhive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.50 | 250 | 250 | 3 | 0.1978 | 0.0512 | 4 | 1 | 1 | 1 | 2 |
| 1 | 1.50 | 250 | 250 | 3 | 0.1794 | 0.0457 | 5 | 1 | 1 | 1 | 2 |
| 2 | 2.50 | 250 | 250 | 3 | 0.1877 | 0.0488 | 3 | 3 | 2 | 0 | 1 |
| 3 | 3.50 | 250 | 250 | 3 | 0.1889 | 0.0491 | 3 | 2 | 1 | 1 | 1 |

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
