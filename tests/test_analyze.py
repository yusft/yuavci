import json
from pathlib import Path

from yuavci import analyze

SNAP = Path(__file__).resolve().parent.parent / "snapshots"


def _report(name):
    return analyze(json.loads((SNAP / name).read_text(encoding="utf-8")))


def test_temiz_sistem():
    r = _report("temiz.json")
    assert r.verdict == "Temiz"
    assert r.score == 0


def test_keylogger_yakalanir():
    r = _report("keylogger.json")
    assert r.verdict == "Tehlikeli"
    titles = " ".join(f.title for f in r.findings)
    assert "Standart dışı klavye filtre sürücüsü" in titles
    assert "İmzasız" in titles
    assert "kullanıcı/geçici klasörde" in titles


def test_imzali_vendor_surucu_dusuk_risk():
    # İmzalı, System32'de, ad ipucu yok -> yalnızca "standart dışı" (orta), tehlikeli değil.
    snap = {
        "upper_filters": ["kbdclass", "VendorKbd"],
        "services": {"VendorKbd": {
            "image_path": "C:\\Windows\\System32\\drivers\\vendorkbd.sys",
            "signed": "Valid", "signer": "CN=Vendor"}},
    }
    r = analyze(snap)
    assert r.verdict == "Şüpheli"
    assert r.score < 40
