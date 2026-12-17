# yuavci

Windows'ta klavye tuşlarını okuyan **çekirdek seviyesi keylogger'ları** avlar. Bir keylogger (ör. [YuKey](https://github.com/yusft)) kendini klavye sınıfına filtre sürücüsü olarak bağlar; bu, kayıt defterindeki `UpperFilters` listesine `kbdclass` dışında bir ad olarak düşer. yuavci bu listeyi okur, her sürücünün imzasını ve konumunu denetler, şüpheli olanı işaretler.

Yalnızca okuma yapar; hiçbir sürücüyü durdurmaz veya silmez. Çekirdek analiz Python 3.10+ standart kütüphanesiyle çalışır.

## Ne arar

- `UpperFilters` / `LowerFilters` içinde bilinen sürücüler (`kbdclass`, dokunmatik vb.) dışında bir giriş.
- Sürücünün **imzasız / doğrulanamayan** olması (`Get-AuthenticodeSignature`).
- Sürücü `.sys` dosyasının **kullanıcı/geçici klasörde** olması (sürücüler `System32\drivers` altında olmalı).
- Ad veya yolda keylogger ipucu (`keylog`, `kbdfilter`, `yukey` …).

Skor: Temiz < 15, Şüpheli 15+, Tehlikeli 40+.

## Kullanım

Canlı tarama (Windows; imza kontrolü için standart yetki yeter):

```bash
python -m yuavci                       # bu makineyi tara
python -m yuavci --save gorunto.json   # tara ve anlık görüntüyü kaydet
python -m yuavci --json
```

Kaydedilmiş bir anlık görüntüyü (başka makineden, ya da örnekler) incele:

```bash
python -m yuavci --snapshot snapshots/keylogger.json
```

Yüksek önemli bulgu varsa çıkış kodu `1` olur; zamanlanmış görev ya da betikle düzenli tarama yapılabilir.

## Test

```bash
pip install pytest
python -m pytest
```

## Yapı

```
yuavci/
  analyze.py   anlık görüntü -> bulgular (çekirdek mantık, işletim sisteminden bağımsız)
  collect.py   canlı Windows anlık görüntüsü (winreg + PowerShell imza)
  model.py     bulgu ve skor
  cli.py       komut satırı
snapshots/     temiz.json ve keylogger.json örnekleri
tests/         pytest
```

Analiz (`analyze.py`) ile toplama (`collect.py`) ayrıdır: mantık her yerde test edilebilir, canlı toplama yalnızca Windows'ta çalışır.

## Sınırlar

Çekirdek klavye filtre sürücülerine bakar. Kullanıcı modunda `SetWindowsHookEx` ile çalışan basit keylogger'ları (farklı bir teknik) bu sürüm kapsamaz. İmzalı ama bilinmeyen bir üretici sürücüsü "standart dışı" olarak orta seviyede işaretlenir; kesin hüküm değildir, incelenmesi gerekir.

## Lisans

MIT
