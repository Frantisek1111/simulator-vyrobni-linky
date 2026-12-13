"""Jednoduchý simulátor výrobní linky se čtyřmi stanovišti."""

import random


# Třída představuje jeden výrobek a jeho průchod linkou.
class Vyrobek:
    # Nastavení počátečních vlastností výrobku
    def __init__(self, cislo, typ):
        self.cislo = cislo
        self.typ = typ
        # Základní postup typu B; typ A má navíc vrtání.
        self.operace = ["Řezání", "Frézování", "Kontrola"]
        if typ == "A":
            self.operace.insert(1, "Vrtání")
        # Index aktuální operace v seznamu.
        self.poradi = 0
        self.zacatek = None
        self.konec = None
        self.vadny = False

    # Vrací název další operace, nebo None po dokončení výroby.
    def dalsi_operace(self):
        if self.poradi < len(self.operace):
            return self.operace[self.poradi]
        return None


class Robot:
    """Základní třída pro všechna výrobní stanoviště."""
    def __init__(self, nazev, doba, povolene_typy):
        self.nazev = nazev
        self.doba = doba
        self.povolene_typy = povolene_typy
        # Fronta čekajících výrobků (FIFO)
        self.fronta = []
        self.vyrobek = None
        self.zbyva = 0
        self.oprava = 0
        # Provozní statistiky stroje
        self.prace = 0
        self.prostoj = 0
        self.porucha_cas = 0
        self.pocet_poruch = 0
        self.zpracovano = 0

    def pridej(self, vyrobek):
        # Kontrola, zda stroj podporuje daný typ výrobku.
        if vyrobek.typ not in self.povolene_typy:
            raise ValueError("Stroj nemůže zpracovat tento typ výrobku.")
        # Přidání výrobku na konec fronty
        self.fronta.append(vyrobek)

    def porouchat(self, doba):
        # Nastavení délky opravy a zvýšení počtu poruch
        self.oprava = doba
        self.pocet_poruch += 1

    def process(self, vyrobek):
        """Dokončení operace na daném stroji."""
        # Posun výrobku na další operaci a zvýšení počtu zpracovaných kusů na daném stroji.
        vyrobek.poradi += 1
        self.zpracovano += 1

    def tick(self, cas, log):
        """Simuluje jednu sekundu provozu stroje."""
        # Během opravy je zpracování výrobku pozastaveno.
        if self.oprava > 0:
            self.oprava -= 1
            self.porucha_cas += 1
            if self.oprava == 0:
                # Záznam času a zprávy o dokončení opravy.
                log.append((cas + 1, self.nazev + ": opraveno"))
            return None

        # Volný stroj převezme první čekající výrobek.
        if self.vyrobek is None and self.fronta:
            self.vyrobek = self.fronta.pop(0)
            self.zbyva = self.doba
            log.append((cas, self.nazev + ": začíná výrobek " + str(self.vyrobek.cislo)))

        # Evidence prostoje stroje
        if self.vyrobek is None:
            self.prostoj += 1
            return None

        # Odpočet doby zpracování a evidence času práce.
        self.zbyva -= 1
        self.prace += 1
        if self.zbyva == 0:
            hotovy = self.vyrobek
            # Volání metody pro dokončení operace
            self.process(hotovy)
            # Uvolnění stroje pro další výrobek.
            self.vyrobek = None
            log.append((cas + 1, self.nazev + ": dokončil výrobek " + str(hotovy.cislo)))
            return hotovy
        return None


# Dědičnost ze třídy Robot
class Rezacka(Robot):
    def __init__(self):
        # Volání konstruktoru rodičovské třídy
        super().__init__("Řezání", 2, ["A", "B"])


# Vrtačka zpracovává pouze typ A.
class Vrtacka(Robot):
    def __init__(self):
        super().__init__("Vrtání", 3, ["A"])


class Frezka(Robot):
    def __init__(self):
        super().__init__("Frézování", 5, ["A", "B"])


class Kontrola(Robot):
    def __init__(self, zmetkovitost):
        super().__init__("Kontrola", 2, ["A", "B"])
        self.zmetkovitost = zmetkovitost

    # Přepsání metody process pro kontrolu kvality
    def process(self, vyrobek):
        # Volání původní metody z rodičovské třídy
        super().process(vyrobek)
        # Vyhodnocení kvality podle zadané zmetkovitosti
        nahodne_cislo = random.random() * 100
        if nahodne_cislo < self.zmetkovitost:
            vyrobek.vadny = True
        else:
            vyrobek.vadny = False


class VyrobniLinka:
    def __init__(self, zmetkovitost):
        # Kompozice: výrobní linka obsahuje objekty jednotlivých strojů.
        self.stroje = [Rezacka(), Vrtacka(), Frezka(), Kontrola(zmetkovitost)]
        self.vyrobky = []
        self.cas = 0
        self.log = []

    # Vytvoření všech výrobků a jejich zařazení na první stanoviště.
    def pridej_vyrobky(self, pocet_a, pocet_b):
        cislo = 1

        # Nejprve se do fronty vloží výrobky A, potom B.
        for i in range(pocet_a):
            vyrobek = Vyrobek(cislo, "A")
            # Všechny výrobky vstupují do systému v čase 0.
            vyrobek.zacatek = 0
            self.vyrobky.append(vyrobek)
            self.stroje[0].pridej(vyrobek)
            cislo += 1

        for i in range(pocet_b):
            vyrobek = Vyrobek(cislo, "B")
            vyrobek.zacatek = 0
            self.vyrobky.append(vyrobek)
            self.stroje[0].pridej(vyrobek)
            cislo += 1

    def spust(self, porucha_stroj=None, cas_poruchy=0, doba_opravy=0):
        """Simulace provozu výrobní linky po jednotlivých sekundách."""
        dokonceno = 0
        # Cyklus běží po sekundách, dokud nejsou všechny výrobky hotové.
        while dokonceno < len(self.vyrobky):
            # Volitelná porucha nastane v zadaném čase na vybraném stroji.
            if porucha_stroj is not None and self.cas == cas_poruchy:
                stroj = self.stroje[porucha_stroj]
                stroj.porouchat(doba_opravy)
                self.log.append((self.cas, stroj.nazev + ": PORUCHA"))

            # Seznam výrobků připravených k přesunu.
            presuny = []
            for stroj in self.stroje:
                # Simulace jedné sekundy provozu stroje.
                hotovy = stroj.tick(self.cas, self.log)
                if hotovy is not None:
                    presuny.append(hotovy)

            # Přesun až po skončení kroku zabrání dvojímu zpracování v jedné sekundě.
            for vyrobek in presuny:
                dalsi = vyrobek.dalsi_operace()
                # None znamená, že výrobek již nemá další operaci.
                if dalsi is None:
                    vyrobek.konec = self.cas + 1
                    dokonceno += 1
                else:
                    # Vyhledání stanoviště podle názvu následující operace.
                    for stroj in self.stroje:
                        if stroj.nazev == dalsi:
                            stroj.pridej(vyrobek)
                            break
            # Posun simulačního času o jednu sekundu.
            self.cas += 1

    # Výpis chronologického průběhu a souhrnných statistik.
    def vypis_vysledky(self):
        print("\n===== PRŮBĚH VÝROBY =====")
        # Seřazení a výpis událostí podle času.
        for cas, zprava in sorted(self.log, key=lambda zaznam: zaznam[0]):
            print("t=" + str(cas) + ": " + zprava)

        # Počet vadných výrobků zjistíme průchodem seznamu všech výrobků.
        vadne = 0
        for vyrobek in self.vyrobky:
            if vyrobek.vadny:
                vadne += 1
        celkem = len(self.vyrobky)
        # Výpis základních statistik výroby.
        print("\n===== STATISTIKY =====")
        print("Zpracováno:", celkem)
        print("Vyhovující:", celkem - vadne)
        print("Zmetky:", vadne)
        print("Skutečná zmetkovitost:", round(100 * vadne / celkem, 1), "%")
        print("Celkový čas:", self.cas, "s")
        # Průchodní čas zahrnuje práci i čekání od vstupu do dokončení.
        soucet = 0
        for vyrobek in self.vyrobky:
            soucet += vyrobek.konec - vyrobek.zacatek
        prumer = soucet / celkem
        print("Průměrný průchodní čas:", round(prumer, 1), "s")
        # Výpis statistik jednotlivých strojů.
        for stroj in self.stroje:

            # Výpočet procentuálního vytížení stroje.
            vyuziti = 100 * stroj.prace / self.cas
            
            print(stroj.nazev + ":", "kusů", stroj.zpracovano,
                  "| práce", stroj.prace, "s | prostoj", stroj.prostoj,
                  "s | porucha", stroj.porucha_cas, "s | poruchy", stroj.pocet_poruch,
                  "| vytížení", round(vyuziti, 1), "%")


# Načtení celého čísla s kontrolou povoleného rozsahu.
def nacti_cislo(text, minimum, maximum=None):
    while True:
        # try/except zachytí neplatný převod vstupu na int.
        try:
            hodnota = int(input(text))
            if hodnota >= minimum and (maximum is None or hodnota <= maximum):
                return hodnota
        except ValueError:
            pass
        print("Zadej platné celé číslo.")


def main():
    print("===== SIMULÁTOR VÝROBNÍ LINKY =====")

    # Zabránění spuštění simulace bez výrobků.
    while True:
        pocet_a = nacti_cislo("Počet výrobků A: ", 0)
        pocet_b = nacti_cislo("Počet výrobků B: ", 0)
    
        if pocet_a + pocet_b > 0:
            break
    
        print("Musíš zadat alespoň jeden výrobek.")
    # Zadání zmetkovitosti a vytvoření výrobní linky s výrobky.
    zmetkovitost = nacti_cislo("Zmetkovitost (%): ", 0, 100)
    linka = VyrobniLinka(zmetkovitost)
    linka.pridej_vyrobky(pocet_a, pocet_b)

    # Volitelné zadání jedné poruchy stroje.
    if input("Simulovat poruchu? (a/n): ").strip().lower() == "a":
        # enumerate poskytuje index i objekt stroje.
        for i, stroj in enumerate(linka.stroje):
            print(str(i + 1) + ".", stroj.nazev)
        # Uživatelské číslování 1–4 převádíme na indexy 0–3.
        volba = nacti_cislo("Číslo stroje: ", 1, 4) - 1
        cas = nacti_cislo("Čas poruchy (s): ", 0)
        oprava = nacti_cislo("Doba opravy (s): ", 1)
        linka.spust(volba, cas, oprava)
    else:
        linka.spust()
    linka.vypis_vysledky()


# main se spustí jen přímo, nikoli při importu v automatických testech.
if __name__ == "__main__":
    main()
