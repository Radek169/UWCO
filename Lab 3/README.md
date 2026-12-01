# Laboratorium 3 — IAM i prywatne dane w S3

## Konfiguracja

- Wariant: zamówienia (Orders).
- Region: Europe (Stockholm), `eu-north-1`.
- Środowisko: własne konto AWS, własny bucket `uwb-lab3-studentr-2026`.
- Oznaczenie zasobów: `studentr`.
- Block all public access: włączone przy tworzeniu bucketu.
- Szyfrowanie: SSE-S3.

## Dane i uprawnienia

Plik `orders.csv` zawiera nagłówek i 12 rekordów. Klucz w S3: `studentr/input/orders.csv`. Plik kontrolny `control.txt` został przesłany pod klucz `control/control.txt` w tym samym buckecie.

Dane przygotowano przez konsolę AWS na koncie StudentR. Typ tożsamości użytej do przesłania plików nie został oddzielnie zweryfikowany. Do obu prób odczytu użyto tej samej roli IAM: `Lab3-S3-Reader-Role`, przez funkcję Lambda `Lab3-S3-Access-Test`.

Polityka `Lab3-S3-ReadOnly-StudentR` przyznaje wyłącznie `s3:GetObject` dla `studentr/*`. Nie przyznaje `s3:ListBucket`: klucze obu obiektów są znane, więc listowanie nie jest potrzebne. Prefiks `control/` jest poza zakresem polityki.

## Wyniki

Test `Lab3AccessTest`, 1 grudnia 2026 r., status wykonania funkcji: `Succeeded`.

| Obiekt | Wynik |
| --- | --- |
| `studentr/input/orders.csv` | `SUCCESS` — nagłówek i 12 rekordów |
| `control/control.txt` | `AccessDenied` — oczekiwany wynik |

Oba wyniki pochodzą z jednego wywołania funkcji i tej samej sesji roli. Odmowa dotyczy istniejącego obiektu, którego przesłanie do S3 zakończyło się sukcesem.

Dowód tekstowy: [test-result.txt](test-result.txt) (wynik przekazany z konsoli; numer konta zanonimizowany). Polityka: [iam-policy.json](iam-policy.json). Kod testu: [lambda_function.py](lambda_function.py).

Wniosek: dostęp do prywatnej próbki jest możliwy w granicach nadanych uprawnień, natomiast odczyt obiektu spoza dozwolonego prefiksu zostaje odrzucony.

Instrukcja: https://github.com/valdemarcz/UWB/blob/main/lab-03-iam-s3.md
