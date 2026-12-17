"""Klavye sürücüsü anlık görüntüsünü inceler.

Bir keylogger (ör. YuKey) klavye sınıfına kendi filtre sürücüsünü bağlar;
bu da kayıt defterindeki UpperFilters listesine `kbdclass` dışında bir ad
olarak yansır. Burada o listeyi ve her sürücünün imzası ile konumunu denetleriz.
"""
from __future__ import annotations

from .model import Report

# Standart ve bilinen meşru klavye filtre/port sürücüleri.
TRUSTED = {
    "kbdclass", "kbdhid", "i8042prt", "terminpt",   # Windows
    "syntp", "etd", "elan", "applekeyboard", "hidusb",  # yaygın dokunmatik/giriş
}
# Sürücü .sys dosyasının BULUNMAMASI gereken (kullanıcı yazabilir) konumlar.
SUSPICIOUS_DIRS = ("\\users\\", "\\temp\\", "\\appdata\\", "\\public\\",
                   "\\downloads\\", "\\programdata\\", "\\windows\\temp\\")
# Dosya/servis adında geçen bilinen keylogger ipuçları.
KEYLOG_HINTS = ("keylog", "klog", "kbdfilter", "keyhook", "spy", "capture", "yukey")


def _looks_trusted(name: str) -> bool:
    n = name.lower()
    return any(n == t or n.startswith(t) for t in TRUSTED)


def analyze(snapshot: dict) -> Report:
    report = Report()
    services = {k.lower(): v for k, v in snapshot.get("services", {}).items()}
    filters = [(f, "UpperFilters") for f in snapshot.get("upper_filters", [])]
    filters += [(f, "LowerFilters") for f in snapshot.get("lower_filters", [])]

    non_standard = 0
    for name, where in filters:
        if _looks_trusted(name):
            continue
        non_standard += 1
        svc = services.get(name.lower(), {})
        image = str(svc.get("image_path", ""))
        signed = str(svc.get("signed", "")).lower()

        report.add("medium", "Standart dışı klavye filtre sürücüsü",
                   f"{where} listesinde '{name}'. Klavye tuşlarını okuyabilir.", name)

        if signed and signed != "valid":
            report.add("high", "İmzasız / doğrulanamayan sürücü",
                       f"'{name}' imza durumu: {svc.get('signed')}.", name)
        low = image.lower()
        if any(d in low for d in SUSPICIOUS_DIRS):
            report.add("high", "Sürücü kullanıcı/geçici klasörde",
                       f"'{name}' -> {image}. Sürücüler System32\\drivers altında olmalı.", name)
        if any(h in name.lower() or h in low for h in KEYLOG_HINTS):
            report.add("high", "Ad/yol keylogger ipucu içeriyor",
                       f"'{name}' -> {image or '(yol yok)'}.", name)

    if non_standard == 0:
        report.add("info", "Standart dışı klavye sürücüsü yok",
                   "UpperFilters yalnızca bilinen sürücüleri içeriyor.")
    return report
