import unittest
from simulator import Vyrobek, Vrtacka, Frezka, VyrobniLinka


class TestVyrobniLinka(unittest.TestCase):
    def test_tri_vyrobky(self):
        linka = VyrobniLinka([Vrtacka(), Frezka()])
        for cislo in range(1, 4):
            linka.pridej_vyrobek(Vyrobek(cislo))
        linka.spust()
        self.assertEqual(linka.cas, 18)
        self.assertTrue(all(v.dokonceny for v in linka.vyrobky))
        self.assertEqual(linka.vyrobky[0].historie, ["Vrtačka", "Frézka"])

    def test_porucha_prodlouzi_vyrobu(self):
        linka = VyrobniLinka([Vrtacka(), Frezka()])
        linka.pridej_vyrobek(Vyrobek(1))
        linka.spust(porucha_v_case=4, doba_opravy=3)
        self.assertEqual(linka.cas, 11)
        self.assertEqual(linka.stroje[-1].pocet_poruch, 1)
        self.assertEqual(linka.stroje[-1].prostoje, 6)  # 3 s čekání + 3 s opravy

    def test_neplatny_cas(self):
        with self.assertRaises(ValueError):
            Vrtacka(0)


if __name__ == "__main__":
    unittest.main()
