# Simulátor výrobní linky

Výuková semestrální aplikace v Pythonu. Simuluje průchod výrobků dvěma stroji (Vrtačka → Frézka), fronty, časové kroky a volitelnou poruchu frézky.

## Spuštění

V terminálu otevřete složku projektu a spusťte:

```bash
python simulator.py
```

Zadejte počet výrobků a případně čas poruchy a dobu opravy.

## Testy

```bash
python -m unittest -v
```

## Struktura

- `simulator.py` – třídy `Vyrobek`, `Stroj`, `Vrtacka`, `Frezka`, `VyrobniLinka` a uživatelské rozhraní
- `test_simulator.py` – základní automatické testy

## Principy OOP

- **Dědičnost:** `Vrtacka` a `Frezka` dědí ze `Stroj`.
- **Polymorfismus:** `Frezka.zpracuj()` rozšiřuje metodu předka.
- **Kompozice:** `VyrobniLinka` obsahuje stroje a výrobky.
- **Správa stavu:** stroje udržují fronty, stav, čas práce a poruchy.

## Model a omezení

- Časový krok je jedna sekunda; obě stanice pracují souběžně.
- Dokončený výrobek je předán následujícímu stroji až na konci kroku.
- Porucha se zadává podle času simulace a týká se pouze posledního stroje (Frézky).
- Při poruše se rozpracovaná operace pozastaví a po opravě pokračuje.
- V této verzi nejsou zmetky, náhodné poruchy ani rozlišení typů dílů; jde o rozšiřitelný základ.

## GitHub

Pro splnění formálních požadavků zadání je nutné projekt vložit do vlastního GitHub repozitáře a průběžně vytvářet smysluplné commity. Soubor ZIP sám o sobě historii commitů neobsahuje.
