# Paralelni algoritmi - prvi projekat

Kod projekta nalazi se u direktorijumu [prvi](prvi/).

- [Pokretanje, parametri, algoritam i protokol komunikacije](prvi/README.md)
- [Izvestaj i poredjenja P1-P6](prvi/IZVESTAJ.md)
- [Sacuvana merenja, arhive, CSV i JSON](prvi/rezultati/README.md)

Brzo pokretanje u PowerShell-u:

```powershell
cd prvi
py -m pip install -r requirements.txt
$env:ENV_FAJL = ".env.jedna_nit"
py -B main.py
```

za vise niti koristimo ".env.jedna_nit", a za vise procesa "".env.vise_procesa""

