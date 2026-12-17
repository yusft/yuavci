"""Canlı Windows sisteminden klavye sürücüsü anlık görüntüsü toplar.

Yalnızca Windows'ta çalışır ve yalnızca okuma yapar; hiçbir şeyi değiştirmez.
İmza kontrolü için PowerShell Get-AuthenticodeSignature kullanılır.
"""
from __future__ import annotations

import os
import subprocess
import sys

# Kurulu Sınıf GUID'i: Klavye.
KEYBOARD_CLASS = r"{4D36E96B-E325-11CE-BFC1-08002BE10318}"


def _resolve(path: str) -> str:
    """ImagePath'i gerçek dosya yoluna çevirir."""
    p = path.strip().replace("\\??\\", "")
    root = os.environ.get("SystemRoot", r"C:\Windows")
    p = p.replace("\\SystemRoot", root).replace("%SystemRoot%", root)
    if p.lower().startswith("system32"):
        p = os.path.join(root, p)
    return p


def _signature(path: str) -> tuple[str, str]:
    if not path or not os.path.exists(path):
        return ("FileNotFound", "")
    cmd = (f"$s=Get-AuthenticodeSignature -LiteralPath '{path}';"
           f"\"$($s.Status)|$($s.SignerCertificate.Subject)\"")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        status, _, signer = out.partition("|")
        return (status or "UnknownError", signer)
    except Exception:
        return ("UnknownError", "")


def _reg_multi(key, name: str) -> list[str]:
    import winreg
    try:
        value, _ = winreg.QueryValueEx(key, name)
        return [v for v in value if v]
    except FileNotFoundError:
        return []


def collect() -> dict:
    if sys.platform != "win32":
        raise RuntimeError("Canlı tarama yalnızca Windows'ta çalışır. --snapshot kullanın.")
    import winreg

    base = winreg.HKEY_LOCAL_MACHINE
    class_path = rf"SYSTEM\CurrentControlSet\Control\Class\{KEYBOARD_CLASS}"
    with winreg.OpenKey(base, class_path) as k:
        upper = _reg_multi(k, "UpperFilters")
        lower = _reg_multi(k, "LowerFilters")

    services: dict[str, dict] = {}
    for name in dict.fromkeys(upper + lower + ["kbdclass"]):
        try:
            with winreg.OpenKey(base, rf"SYSTEM\CurrentControlSet\Services\{name}") as sk:
                image = _resolve(str(winreg.QueryValueEx(sk, "ImagePath")[0]))
        except FileNotFoundError:
            image = ""
        status, signer = _signature(image)
        services[name] = {"image_path": image, "signed": status, "signer": signer}

    return {"class": "Keyboard", "upper_filters": upper,
            "lower_filters": lower, "services": services}
