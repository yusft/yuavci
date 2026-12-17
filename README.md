# yuavci

Windows'ta çekirdek seviyesinde çalışan keylogger'ları arar. Bu tür keylogger'lar kendini klavye sürücüsüne "filtre" olarak bağlar; yuavci bu filtreleri listeler ve şüpheli olanları işaretler.

## Özellikler

- Klavye sınıfının `UpperFilters` / `LowerFilters` listesini okur
- Sürücünün dijital imzasını kontrol eder
- Kullanıcı veya geçici klasördeki sürücüleri yakalar
- Adında keylogger ipucu olanları işaretler
- Sadece okur, hiçbir şeyi silmez veya durdurmaz

## Kurulum

Windows ve Python 3.10 veya üstü gerekir. Harici paket kullanmaz.

```bash
git clone https://github.com/yusft/yuavci.git
cd yuavci
```

## Kullanım

```bash
python -m yuavci                                     # bu bilgisayarı tara
python -m yuavci --snapshot snapshots/keylogger.json # örnek sonucu gör
python -m yuavci --json
```

Örnek çıktı:

```
Skor   : 100/100  ->  Tehlikeli
[YUKSEK] İmzasız / doğrulanamayan sürücü
[YUKSEK] Sürücü kullanıcı/geçici klasörde
```

Tehlikeli bulgu varsa çıkış kodu `1` olur.

## Test

```bash
pip install pytest
python -m pytest
```

## Sorumluluk Reddi

Bu araç eğitim ve savunma amaçlı geliştirilmiştir. Yalnızca sahibi olduğun ya da test etmek için açık izin aldığın sistemlerde kullan. Aracın kullanımından doğan tüm sorumluluk kullanıcıya aittir; geliştirici, yanlış kullanım veya ortaya çıkabilecek herhangi bir zarardan sorumlu tutulamaz.

## Lisans

MIT
