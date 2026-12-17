"""Komut satırı: yuavci [--snapshot dosya.json] [--save dosya.json] [--json]"""
from __future__ import annotations

import argparse
import json
import sys

from .analyze import analyze

_SEV = {"high": "YUKSEK", "medium": "ORTA", "low": "DUSUK", "info": "BILGI"}


def _text(report) -> str:
    lines = [f"Skor   : {report.score}/100  ->  {report.verdict}", "-" * 56]
    for f in sorted(report.findings, key=lambda x: -x.points):
        lines.append(f"[{_SEV.get(f.severity, f.severity):6}] {f.title}")
        if f.detail:
            lines.append(f"         {f.detail}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="yuavci",
                                 description="Windows klavye filtre sürücüsü / keylogger avcısı")
    ap.add_argument("--snapshot", help="Canlı tarama yerine bu JSON anlık görüntüsünü incele")
    ap.add_argument("--save", help="Canlı anlık görüntüyü bu dosyaya yaz")
    ap.add_argument("--json", action="store_true", help="Raporu JSON ver")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if args.snapshot:
        snapshot = json.loads(open(args.snapshot, encoding="utf-8").read())
    else:
        from .collect import collect
        try:
            snapshot = collect()
        except RuntimeError as e:
            print(e, file=sys.stderr)
            return 2

    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=2)

    report = analyze(snapshot)
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2) if args.json
          else _text(report))
    # Betik ve zamanlanmış görevlerde kullanılabilsin: yüksek bulgu varsa 1.
    return 1 if any(f.severity == "high" for f in report.findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
