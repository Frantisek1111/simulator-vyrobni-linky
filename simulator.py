"""Jednoduchý simulátor výrobní linky se čtyřmi stanovišti."""

import random


class Vyrobek:
    def __init__(self, cislo, typ):
        self.cislo = cislo
        self.typ = typ
        self.operace = ["Řezání", "Frézování", "Kontrola"]
        if typ == "A":
            self.operace.insert(1, "Vrtání")
        self.poradi = 0
        self.zacatek = None
        self.konec = None
        self.vadny = False

    def dalsi_operace(self):
        if self.poradi < len(self.operace):
            return self.operace[self.poradi]
        return None


class Robot:
    """Společné vlastnosti a chování všech stanovišť."""
    def __init__(self, nazev, doba, povolene_typy):
        self.nazev = nazev
        self.doba = doba
        self.povolene_typy = povolene_typy
        self.fronta = []
        self.vyrobek = None
        self.zbyva = 0
        self.oprava = 0
        self.stav = "čeká"
        self.prace = 0
        self.prostoj = 0
        self.porucha_cas = 0
        self.pocet_poruch = 0
        self.zpracovano = 0

    def pridej(self, vyrobek):
        if vyrobek.typ not in self.povolene_typy:
            raise ValueError("Stroj nemůže zpracovat tento typ výrobku.")
        self.fronta.append(vyrobek)

    def porouchat(self, doba):
        self.oprava = doba
        self.pocet_poruch += 1
        self.stav = "porucha"

    def process(self, vyrobek):
        """Dokončení operace; kontrola tuto metodu rozšíří."""
        vyrobek.poradi += 1
        self.zpracovano += 1

    def tick(self, cas, log):
        """Provede jednu sekundu provozu. Vrací případný hotový výrobek."""
        if self.oprava > 0:
            self.oprava -= 1
            self.porucha_cas += 1
            self.stav = "porucha"
            if self.oprava == 0:
                log.append((cas + 1, self.nazev + ": opraveno"))
            return None

        if self.vyrobek is None and self.fronta:
            self.vyrobek = self.fronta.pop(0)
            self.zbyva = self.doba
            log.append((cas, self.nazev + ": začíná výrobek " + str(self.vyrobek.cislo)))

        if self.vyrobek is None:
            self.stav = "čeká"
            self.prostoj += 1
            return None

        self.stav = "pracuje"
        self.zbyva -= 1
        self.prace += 1
        if self.zbyva == 0:
            hotovy = self.vyrobek
            self.process(hotovy)
            self.vyrobek = None
            log.append((cas + 1, self.nazev + ": dokončil výrobek " + str(hotovy.cislo)))
            return hotovy
        return None


class Rezacka(Robot):
    def __init__(self):
        super().__init__("Řezání", 2, ["A", "B"])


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

    def process(self, vyrobek):
        super().process(vyrobek)
        vyrobek.vadny = random.random() * 100 < self.zmetkovitost


class VyrobniLinka:
    def __init__(self, zmetkovitost):
        self.stroje = [Rezacka(), Vrtacka(), Frezka(), Kontrola(zmetkovitost)]
        self.vyrobky = []
        self.cas = 0
        self.log = []

    def pridej_vyrobky(self, pocet_a, pocet_b):
           cislo = 1
   
           for i in range(pocet_a):
               vyrobek = Vyrobek(cislo, "A")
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
        """V každém kroku pracují všechny stroje, potom se díly přesunou."""
        dokonceno = 0
        while dokonceno < len(self.vyrobky):
            if porucha_stroj is not None and self.cas == cas_poruchy:
                stroj = self.stroje[porucha_stroj]
                stroj.porouchat(doba_opravy)
                self.log.append((self.cas, stroj.nazev + ": PORUCHA"))

            presuny = []
            for stroj in self.stroje:
                hotovy = stroj.tick(self.cas, self.log)
                if hotovy is not None:
                    presuny.append(hotovy)

            # Přesun až po skončení kroku zabrání dvojímu zpracování v jedné sekundě.
            for vyrobek in presuny:
                dalsi = vyrobek.dalsi_operace()
                if dalsi is None:
                    vyrobek.konec = self.cas + 1
                    dokonceno += 1
                else:
                    for stroj in self.stroje:
                        if stroj.nazev == dalsi:
                            stroj.pridej(vyrobek)
                            break
            self.cas += 1

    def vypis_vysledky(self):
        print("\n===== PRŮBĚH VÝROBY =====")
        # Při stejném čase zachováme původní pořadí událostí.
        for cas, zprava in sorted(self.log, key=lambda zaznam: zaznam[0]):
            print("t=" + str(cas) + ": " + zprava)

        vadne = 0
        for vyrobek in self.vyrobky:
            if vyrobek.vadny:
                vadne += 1
        celkem = len(self.vyrobky)
        print("\n===== STATISTIKY =====")
        print("Zpracováno:", celkem)
        print("Vyhovující:", celkem - vadne)
        print("Zmetky:", vadne)
        print("Skutečná zmetkovitost:", round(100 * vadne / celkem, 1), "%")
        print("Celkový čas:", self.cas, "s")
        prumer = sum(v.konec - v.zacatek for v in self.vyrobky) / celkem
        print("Průměrný průchodní čas:", round(prumer, 1), "s")
        for stroj in self.stroje:
            vyuziti = 100 * stroj.prace / self.cas
            print(stroj.nazev + ":", "kusů", stroj.zpracovano,
                  "| práce", stroj.prace, "s | prostoj", stroj.prostoj,
                  "s | porucha", stroj.porucha_cas, "s | poruchy", stroj.pocet_poruch,
                  "| vytížení", round(vyuziti, 1), "%")


def nacti_cislo(text, minimum, maximum=None):
    while True:
        try:
            hodnota = int(input(text))
            if hodnota >= minimum and (maximum is None or hodnota <= maximum):
                return hodnota
        except ValueError:
            pass
        print("Zadej platné celé číslo.")


def main():
    print("===== SIMULÁTOR VÝROBNÍ LINKY =====")

    while True:
        pocet_a = nacti_cislo("Počet výrobků A: ", 0)
        pocet_b = nacti_cislo("Počet výrobků B: ", 0)
    
        if pocet_a + pocet_b > 0:
            break
    
        print("Musíš zadat alespoň jeden výrobek.")
    
    zmetkovitost = nacti_cislo("Zmetkovitost (%): ", 0, 100)
    linka = VyrobniLinka(zmetkovitost)
    linka.pridej_vyrobky(pocet_a, pocet_b)

    if input("Simulovat poruchu? (a/n): ").strip().lower() == "a":
        for i, stroj in enumerate(linka.stroje):
            print(str(i + 1) + ".", stroj.nazev)
        volba = nacti_cislo("Číslo stroje: ", 1, 4) - 1
        cas = nacti_cislo("Čas poruchy (s): ", 0)
        oprava = nacti_cislo("Doba opravy (s): ", 1)
        linka.spust(volba, cas, oprava)
    else:
        linka.spust()
    linka.vypis_vysledky()


if __name__ == "__main__":
    main()
