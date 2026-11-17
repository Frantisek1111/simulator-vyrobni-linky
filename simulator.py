"""Jednoduchá diskrétní simulace výrobní linky: vrtačka -> frézka."""
from collections import deque


class Vyrobek:
    """Jeden díl procházející výrobní linkou."""

    def __init__(self, cislo):
        self.cislo = cislo
        self.historie = []
        self.dokonceny = False
        self.cas_dokonceni = None


class Stroj:
    """Společné chování výrobních stanic."""

    def __init__(self, nazev, doba_zpracovani):
        if doba_zpracovani <= 0:
            raise ValueError("Doba zpracování musí být kladná.")
        self.nazev = nazev
        self.doba_zpracovani = doba_zpracovani
        self.fronta = deque()
        self.aktualni_vyrobek = None
        self.zbyvajici_cas = 0
        self.stav = "čeká"
        self.prostoje = 0
        self.pocet_zpracovanych = 0
        self.pocet_poruch = 0
        self.zbyvajici_oprava = 0

    def pridej_do_fronty(self, vyrobek):
        self.fronta.append(vyrobek)

    def porouchat(self, doba_opravy):
        if doba_opravy <= 0:
            raise ValueError("Doba opravy musí být kladná.")
        if self.stav == "porucha":
            return
        self.stav = "porucha"
        self.zbyvajici_oprava = doba_opravy
        self.pocet_poruch += 1

    def zpracuj(self, vyrobek):
        """Po dokončení operace zaznamená název stanice."""
        vyrobek.historie.append(self.nazev)

    def tick(self, cas, log):
        """Posune stav stroje o jednu sekundu; vrátí hotový díl nebo None."""
        if self.stav == "porucha":
            self.prostoje += 1
            self.zbyvajici_oprava -= 1
            if self.zbyvajici_oprava == 0:
                self.stav = "pracuje" if self.aktualni_vyrobek else "čeká"
                log.append(f"t={cas + 1}: {self.nazev} opravena")
            return None

        if self.aktualni_vyrobek is None and self.fronta:
            self.aktualni_vyrobek = self.fronta.popleft()
            self.zbyvajici_cas = self.doba_zpracovani
            log.append(f"t={cas}: {self.nazev} začíná výrobek {self.aktualni_vyrobek.cislo}")

        if self.aktualni_vyrobek is None:
            self.stav = "čeká"
            self.prostoje += 1
            return None

        self.stav = "pracuje"
        self.zbyvajici_cas -= 1
        if self.zbyvajici_cas > 0:
            return None

        hotovy = self.aktualni_vyrobek
        self.zpracuj(hotovy)
        self.pocet_zpracovanych += 1
        self.aktualni_vyrobek = None
        self.stav = "čeká"
        log.append(f"t={cas + 1}: {self.nazev} dokončila výrobek {hotovy.cislo}")
        return hotovy


class Vrtacka(Stroj):
    def __init__(self, doba_zpracovani=3):
        super().__init__("Vrtačka", doba_zpracovani)


class Frezka(Stroj):
    def __init__(self, doba_zpracovani=5):
        super().__init__("Frézka", doba_zpracovani)

    def zpracuj(self, vyrobek):
        """Frézka navíc označí díl jako dokončený."""
        super().zpracuj(vyrobek)
        vyrobek.dokonceny = True


class VyrobniLinka:
    """Řídí výrobky a stroje po diskrétních časových krocích."""

    def __init__(self, stroje):
        if not stroje:
            raise ValueError("Linka musí mít alespoň jeden stroj.")
        self.stroje = stroje
        self.vyrobky = []
        self.cas = 0
        self.log = []

    def pridej_vyrobek(self, vyrobek):
        self.vyrobky.append(vyrobek)
        self.stroje[0].pridej_do_fronty(vyrobek)

    def krok(self):
        """Každý stroj pracuje jednu sekundu; hotové díly putují dál."""
        predane = []
        for index, stroj in enumerate(self.stroje):
            hotovy = stroj.tick(self.cas, self.log)
            if hotovy is not None:
                if index + 1 < len(self.stroje):
                    predane.append((self.stroje[index + 1], hotovy))
                else:
                    hotovy.cas_dokonceni = self.cas + 1
        # Předání až na konci kroku: díl nepracuje na dvou strojích současně.
        for dalsi_stroj, vyrobek in predane:
            dalsi_stroj.pridej_do_fronty(vyrobek)
        self.cas += 1

    def hotovo(self):
        return all(v.dokonceny for v in self.vyrobky)

    def spust(self, porucha_v_case=None, doba_opravy=0, max_cas=100000):
        if not self.vyrobky:
            return
        if porucha_v_case is not None and porucha_v_case < 0:
            raise ValueError("Čas poruchy nesmí být záporný.")
        while not self.hotovo() and self.cas < max_cas:
            if porucha_v_case is not None and self.cas == porucha_v_case:
                self.stroje[-1].porouchat(doba_opravy)
                self.log.append(f"t={self.cas}: {self.stroje[-1].nazev} porucha")
            self.krok()
        if not self.hotovo():
            raise RuntimeError("Simulace překročila maximální čas.")

    def vypis_vysledky(self):
        print("\n===== PRŮBĚH VÝROBY =====")
        for udalost in self.log:
            print(udalost)
        dokoncene = sum(v.dokonceny for v in self.vyrobky)
        print("\n===== STATISTIKY =====")
        print("Počet výrobků:", len(self.vyrobky))
        print("Dokončeno:", dokoncene)
        print("Úspěšnost:", round(100 * dokoncene / len(self.vyrobky), 1), "%")
        print("Celkový čas linky:", self.cas, "sekund")
        for stroj in self.stroje:
            print(f"{stroj.nazev}: zpracováno {stroj.pocet_zpracovanych}, "
                  f"prostoje {stroj.prostoje} s, poruchy {stroj.pocet_poruch}")


def nacti_cele_cislo(vyzva, minimum=0):
    while True:
        try:
            hodnota = int(input(vyzva))
            if hodnota >= minimum:
                return hodnota
        except ValueError:
            pass
        print(f"Zadejte celé číslo alespoň {minimum}.")


def main():
    print("SIMULÁTOR VÝROBNÍ LINKY")
    pocet = nacti_cele_cislo("Počet výrobků: ", 1)
    linka = VyrobniLinka([Vrtacka(), Frezka()])
    for cislo in range(1, pocet + 1):
        linka.pridej_vyrobek(Vyrobek(cislo))

    cas_poruchy = None
    doba_opravy = 0
    if input("Simulovat poruchu frézky? (a/n): ").strip().lower() == "a":
        cas_poruchy = nacti_cele_cislo("Čas poruchy v sekundách: ")
        doba_opravy = nacti_cele_cislo("Doba opravy v sekundách: ", 1)

    linka.spust(cas_poruchy, doba_opravy)
    linka.vypis_vysledky()


if __name__ == "__main__":
    main()
