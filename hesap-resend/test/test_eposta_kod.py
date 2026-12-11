import json
import os
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import eposta_kod as ek  # noqa: E402


class SahteGonderici:
    def __init__(self):
        self.gidenler = []

    def __call__(self, ayar, kime, mail, idem=None):
        self.gidenler.append((kime, mail))
        return "sahte-id"


def servis(**ek_ayar):
    ayar = dict(ek.VARSAYILANLAR, RESEND_API_KEY="re_test", KOD_DB=":memory:", ADRES_BEKLEME_SN="0")
    ayar.update(ek_ayar)
    g = SahteGonderici()
    return ek.KodServisi(ayar=ayar, gonderici=g, arka_plan=False), g


def koddan(mail):
    return mail["subject"].split(" ")[0]


class Testler(unittest.TestCase):
    def test_kayit_kodu_gider_ve_dogrulanir(self):
        s, g = servis()
        c = s.kod_iste("Ali@Ornek.com ", "kayit", "1.1.1.1", hesap_var=False)
        self.assertEqual(c, ek.GENEL_CEVAP)
        self.assertEqual(len(g.gidenler), 1)
        kime, mail = g.gidenler[0]
        self.assertEqual(kime, "ali@ornek.com")
        kod = koddan(mail)
        self.assertRegex(kod, r"^\d{6}$")
        self.assertIn(kod, mail["html"])
        self.assertFalse(s.kod_dogrula("ali@ornek.com", "sifre", kod))   # başka amaç
        self.assertTrue(s.kod_dogrula("ALI@ornek.com", "kayit", kod))
        self.assertFalse(s.kod_dogrula("ali@ornek.com", "kayit", kod))   # bir kez kullanılır

    def test_kayitli_adres_sizdirmaz(self):
        s, g = servis()
        a = s.kod_iste("var@ornek.com", "kayit", "1.1.1.1", hesap_var=True)
        b = s.kod_iste("yok@ornek.com", "kayit", "1.1.1.1", hesap_var=False)
        self.assertEqual(a, b)
        self.assertIn("zaten", g.gidenler[0][1]["subject"])
        self.assertNotRegex(g.gidenler[0][1]["subject"], r"^\d{6}")

    def test_sifre_sadece_hesap_varsa(self):
        s, g = servis()
        a = s.kod_iste("yok@ornek.com", "sifre", "1.1.1.1", hesap_var=False)
        b = s.kod_iste("var@ornek.com", "sifre", "1.1.1.1", hesap_var=True, ad="Deniz")
        self.assertEqual(a, b)
        self.assertEqual([k for k, _ in g.gidenler], ["var@ornek.com"])
        self.assertIn("Deniz", g.gidenler[0][1]["html"])

    def test_yanlis_deneme_siniri(self):
        s, g = servis()
        s.kod_iste("a@ornek.com", "sifre", None, hesap_var=True)
        kod = koddan(g.gidenler[0][1])
        yanlis = "000000" if kod != "000000" else "111111"
        for _ in range(5):
            self.assertFalse(s.kod_dogrula("a@ornek.com", "sifre", yanlis))
        self.assertFalse(s.kod_dogrula("a@ornek.com", "sifre", kod))  # 5 yanlıştan sonra doğru da geçmez

    def test_sure_dolunca_gecmez(self):
        s, g = servis(KOD_GECERLILIK_DK="0")
        s.kod_iste("a@ornek.com", "kayit", None)
        self.assertFalse(s.kod_dogrula("a@ornek.com", "kayit", koddan(g.gidenler[0][1])))

    def test_yeni_kod_eskisini_gecersiz_kilar(self):
        s, g = servis()
        s.kod_iste("a@ornek.com", "kayit", None)
        s.kod_iste("a@ornek.com", "kayit", None)
        eski, yeni = koddan(g.gidenler[0][1]), koddan(g.gidenler[1][1])
        if eski != yeni:
            self.assertFalse(s.kod_dogrula("a@ornek.com", "kayit", eski))
        self.assertTrue(s.kod_dogrula("a@ornek.com", "kayit", yeni))

    def test_adres_ve_ip_sinirlari(self):
        s, g = servis()
        for _ in range(6):
            s.kod_iste("a@ornek.com", "kayit", "2.2.2.2")
        self.assertEqual(len(g.gidenler), 3)              # 15 dakikada 3
        s2, g2 = servis(ADRES_15DK_SINIR="100", ADRES_GUN_SINIR="100")
        for i in range(15):
            s2.kod_iste(f"k{i}@ornek.com", "kayit", "3.3.3.3")
        self.assertEqual(len(g2.gidenler), 10)            # IP başına saatte 10

    def test_bekleme_suresi(self):
        s, g = servis(ADRES_BEKLEME_SN="60")
        s.kod_iste("a@ornek.com", "kayit", None)
        s.kod_iste("a@ornek.com", "kayit", None)
        self.assertEqual(len(g.gidenler), 1)

    def test_genel_gunluk_sinir(self):
        s, g = servis(GENEL_GUN_SINIR="4", IP_SAAT_SINIR="100")
        for i in range(8):
            s.kod_iste(f"k{i}@ornek.com", "kayit", None)
        self.assertEqual(len(g.gidenler), 4)

    def test_test_modu_sadece_izinli_adres(self):
        s, g = servis(TEST_ALICI="ben@ornek.com")
        s.kod_iste("baska@ornek.com", "kayit", None)
        s.kod_iste("BEN@ornek.com", "kayit", None)
        self.assertEqual([k for k, _ in g.gidenler], ["ben@ornek.com"])

    def test_gecersiz_adres(self):
        s, g = servis()
        for kotu in ["", "abc", "a@b", "a b@c.com", "x@y.com>,z@w.com", "a" * 300 + "@b.com"]:
            self.assertFalse(s.kod_iste(kotu, "kayit", None)["tamam"])
        self.assertEqual(g.gidenler, [])

    def test_html_kacis(self):
        m = ek.kod_maili("123456", "sifre", ad="<script>x</script>")
        self.assertNotIn("<script>", m["html"])

    def test_kod_db_de_acik_durmaz(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "k.db")
            ayar = dict(ek.VARSAYILANLAR, RESEND_API_KEY="re_test", KOD_DB=yol)
            g = SahteGonderici()
            s = ek.KodServisi(ayar=ayar, gonderici=g, arka_plan=False)
            s.kod_iste("a@ornek.com", "kayit", None)
            kod = koddan(g.gidenler[0][1])
            with open(yol, "rb") as f:
                self.assertNotIn(kod.encode(), f.read())
            s2 = ek.KodServisi(ayar=ayar, gonderici=g, arka_plan=False)  # yeniden başlatma
            self.assertTrue(s2.kod_dogrula("a@ornek.com", "kayit", kod))

    def test_arka_plan_cevabi_beklemez(self):
        ayar = dict(ek.VARSAYILANLAR, RESEND_API_KEY="re_test", KOD_DB=":memory:")
        gidenler = []

        def yavas(ayar, kime, mail, idem=None):
            time.sleep(1.0)
            gidenler.append(kime)
            return "id"
        s = ek.KodServisi(ayar=ayar, gonderici=yavas, arka_plan=True)
        t = time.time()
        s.kod_iste("a@ornek.com", "kayit", None)
        self.assertLess(time.time() - t, 0.3)
        s._kuyruk.join()
        self.assertEqual(gidenler, ["a@ornek.com"])


class SahteResend(BaseHTTPRequestHandler):
    durumlar = []
    istekler = []

    def do_POST(self):
        govde = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SahteResend.istekler.append((dict(self.headers), govde))
        durum = SahteResend.durumlar.pop(0) if SahteResend.durumlar else 200
        self.send_response(durum)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        cevap = {"id": "e-1"} if durum == 200 else {"message": "hata"}
        self.wfile.write(json.dumps(cevap).encode())

    def log_message(self, *a):
        pass


class ResendApiTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sunucu = HTTPServer(("127.0.0.1", 0), SahteResend)
        threading.Thread(target=cls.sunucu.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.sunucu.server_port}/emails"

    @classmethod
    def tearDownClass(cls):
        cls.sunucu.shutdown()

    def setUp(self):
        SahteResend.istekler.clear()
        SahteResend.durumlar.clear()

    def test_istek_bicimi(self):
        ayar = dict(ek.VARSAYILANLAR, RESEND_API_KEY="re_abc", RESEND_API_URL=self.url)
        kimlik = ek.resend_gonder(ayar, "a@ornek.com", ek.kod_maili("123456", "kayit"))
        self.assertEqual(kimlik, "e-1")
        basliklar, govde = SahteResend.istekler[0]
        self.assertEqual(basliklar["Authorization"], "Bearer re_abc")
        self.assertIn("Idempotency-Key", basliklar)
        self.assertEqual(govde["to"], ["a@ornek.com"])
        self.assertEqual(govde["from"], "MertixtanStudios <noreply@mertixtanstudios.com>")
        self.assertTrue(govde["subject"].startswith("123456"))

    def test_403_tekrar_denenmez_429_denenir(self):
        ayar = dict(ek.VARSAYILANLAR, RESEND_API_KEY="re_abc", RESEND_API_URL=self.url, KOD_DB=":memory:")
        s = ek.KodServisi(ayar=ayar, arka_plan=False)
        SahteResend.durumlar[:] = [403]
        self.assertFalse(s._tek_gonder("a@ornek.com", "kayit", ek.kod_maili("1", "kayit"), "x"))
        self.assertEqual(len(SahteResend.istekler), 1)
        SahteResend.istekler.clear()
        SahteResend.durumlar[:] = [429]
        self.assertTrue(s._tek_gonder("a@ornek.com", "kayit", ek.kod_maili("1", "kayit"), "y"))
        self.assertEqual(len(SahteResend.istekler), 2)
        # aynı iş tekrar denenince aynı Idempotency-Key gider (çift mail olmaz)
        self.assertEqual(SahteResend.istekler[0][0]["Idempotency-Key"], SahteResend.istekler[1][0]["Idempotency-Key"])

    def test_anahtarsiz_gondermez(self):
        ayar = dict(ek.VARSAYILANLAR, RESEND_API_URL=self.url)
        with self.assertRaises(ek.GonderimHatasi):
            ek.resend_gonder(ayar, "a@ornek.com", ek.kod_maili("123456", "kayit"))
        self.assertEqual(SahteResend.istekler, [])


if __name__ == "__main__":
    unittest.main()
