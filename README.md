
# Simulátor výrobní linky

Semestrální projekt v Pythonu zaměřený na objektově orientované programování (OOP).

Program simuluje průchod výrobků výrobní linkou se čtyřmi stanovišti a umožňuje sledovat průběh výroby, poruchy strojů, zmetkovitost a statistiky.

## Výrobní stanoviště

1. Řezání – 2 sekundy
2. Vrtání – 3 sekundy
3. Frézování – 5 sekund
4. Kontrola – 2 sekundy

## Typy výrobků

- Typ A: Řezání → Vrtání → Frézování → Kontrola
- Typ B: Řezání → Frézování → Kontrola

Výrobky typu B vynechávají vrtání.

## Funkce simulátoru

- Zadání počtu výrobků A a B
- Simulace výroby po sekundách
- Fronty výrobků před jednotlivými stroji
- Simulace poruchy vybraného stroje
- Nastavení procentuální zmetkovitosti
- Výpis průběhu výroby
- Výpočet celkového času výroby
- Výpočet průměrného průchodního času
- Statistiky práce, prostojů a vytížení strojů

## Spuštění

V terminálu otevřete složku projektu a zadejte:

```powershell
py simulator.py
```

Program následně požádá o počty výrobků, zmetkovitost a případnou poruchu stroje.

## Automatické testy

Testy ověřují výrobu obou typů výrobků, poruchu stroje, zmetkovitost a postup operací.

Spuštění testů:

```powershell
py -m unittest -v test_simulator
```

## Struktura projektu

- `simulator.py` – hlavní program a třídy simulátoru
- `test_simulator.py` – automatické testy
- `README.md` – dokumentace projektu

## Objektově orientované programování

Projekt využívá třídy, objekty, dědičnost, přepisování metod a spolupráci objektů.

Hlavní třídy:

- `Vyrobek`
- `Robot`
- `Rezacka`
- `Vrtacka`
- `Frezka`
- `Kontrola`
- `VyrobniLinka`
