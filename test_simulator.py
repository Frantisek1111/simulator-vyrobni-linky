
import unittest
from unittest.mock import patch
from simulator import Vyrobek, VyrobniLinka


class TestVyrobniLinka(unittest.TestCase):

    def test_vyroba_typu_a_b(self):
        linka = VyrobniLinka(0)
        linka.pridej_vyrobky(2, 1)
        linka.spust()

        self.assertEqual(len(linka.vyrobky), 3)
        self.assertTrue(all(v.konec is not None for v in linka.vyrobky))
        self.assertTrue(all(not v.vadny for v in linka.vyrobky))
        self.assertEqual(linka.stroje[1].zpracovano, 2)
        self.assertEqual(linka.stroje[2].zpracovano, 3)

    def test_porucha_stroje(self):
        linka = VyrobniLinka(0)
        linka.pridej_vyrobky(1, 0)
        linka.spust(porucha_stroj=2, cas_poruchy=0, doba_opravy=3)

        self.assertEqual(linka.stroje[2].pocet_poruch, 1)
        self.assertEqual(linka.stroje[2].porucha_cas, 3)
        self.assertIsNotNone(linka.vyrobky[0].konec)

    def test_zmetkovitost(self):
        with patch("simulator.random.random", return_value=0.5):
            linka = VyrobniLinka(100)
            linka.pridej_vyrobky(1, 1)
            linka.spust()

        self.assertTrue(all(v.vadny for v in linka.vyrobky))

    def test_postup_operaci(self):
        vyrobek_a = Vyrobek(1, "A")
        vyrobek_b = Vyrobek(2, "B")

        self.assertEqual(
            vyrobek_a.operace,
            ["Řezání", "Vrtání", "Frézování", "Kontrola"]
        )
        self.assertEqual(
            vyrobek_b.operace,
            ["Řezání", "Frézování", "Kontrola"]
        )


if __name__ == "__main__":
    unittest.main()
