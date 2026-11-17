# LAB2 — Jedna strona, dwa sposoby udostępnienia

## Środowisko i zasoby

Ćwiczenie wykonano na Windows, używając Docker Desktop,
Docker Compose i LocalStack.

- Konfiguracja: ../compose.yaml
- Bucket strony statycznej: raport-koszykow
- Bucket szablonu: raport-szablony
- Obiekt szablonu: s3://raport-szablony/template.html
- Funkcja Lambda: raport-koszykow
- Runtime: Python 3.12
- Handler: lambda_function.handler

LocalStack uruchomiono poleceniem `docker compose up -d`.
Stan sprawdzono poleceniem `docker compose ps`.
Port 4566 udostępniono tylko na 127.0.0.1.
Zamontowano socket Dockera potrzebny do uruchamiania Lambdy.
Token zapisano w lokalnym pliku .env wykluczonym przez .gitignore.

## Polecenia wdrożenia

Zapis poleceń wdrożenia S3, Lambdy i testów oraz ich wyników:
[polecenia.txt](polecenia.txt).

Polecenia AWS wykonywano przez `docker compose exec localstack awslocal`,
kierując je do lokalnego emulatora.

## S3 Website

Adres: http://raport-koszykow.s3-website.localhost.localstack.cloud:4566/

Przesłano www/index.html i www/style.css oraz ustawiono index.html
jako dokument startowy. Polityka bucket-policy.json zezwala
na odczyt obiektów strony.

Po pierwszej publikacji zmieniono zdanie na:
„Raport zostal zaktualizowany po publikacji w S3.”
Ponownie przesłano index.html i sprawdzono stronę pod tym samym adresem.

![Strona S3 po aktualizacji](s3-website-2.png)

## Lambda Function URL

Funkcja odczytuje parametr imie i pobiera template.html z S3
przy każdym poprawnym żądaniu. Zastępuje {{IMIE}} wartością
przetworzoną przez html.escape(). Paczka ZIP zawiera wyłącznie kod funkcji.

Sprawdzono nagłówki „Raport dla Ola” oraz „Raport dla Jan”.

Następnie do szablonu dopisano zdanie:
„Dodano nowe zdanie w szablonie S3 bez ponownego wdrazania funkcji.”
Podmieniono obiekt s3://raport-szablony/template.html.
W odpowiedzi HTTP pojawiło się nowe zdanie bez ponownego wdrażania Lambdy.

![Lambda dla Oli](lambda-ola.png)

![Lambda dla Jana](lambda-jan.png)

## Odpowiedzi HTTP i szablon

| Żądanie | Wynik |
| --- | --- |
| ?imie=Ola | 200, Content-Type: text/html; charset=utf-8 |
| Bez parametru | 400, komunikat z przykładem ?imie=Ola |
| ?imie= | 400, komunikat z przykładem ?imie=Ola |
| Imię zawierające <b>Ola</b> | 200, znaczniki zakodowane jako tekst |

Dowody:
- [HTTP 200 i HTML](http-200.txt)
- [HTTP 400 — brak parametru](http-400-brak.txt)
- [HTTP 400 — pusty parametr](http-400-puste.txt)
- [Znaki specjalne](http-znaki-specjalne.txt)
- [Szablon odczytany z S3](szablon-z-s3.txt)

W obiekcie odczytanym z S3 nadal występuje:
`<h1>Raport dla {{IMIE}}</h1>`.
Funkcja nie nadpisuje szablonu imieniem.

## Wniosek

W wariancie statycznym S3 dostarcza przeglądarce zapisany plik HTML
oraz osobny arkusz CSS. Taka strona wystarcza, gdy treść jest jednakowa
dla wszystkich i nie wymaga przetwarzania żądania.

W drugim wariancie Lambda pobiera szablon z S3, wstawia imię
z parametru i zwraca gotowy HTML przez Function URL.
Przechowywanie szablonu osobno pozwala zmieniać treść i wygląd strony
bez ponownego pakowania i wdrażania kodu funkcji.

Adres Function URL: http://a3wmx8yoflmzp1m65nmrvwilaglsff5b.lambda-url.us-east-1.localhost.localstack.cloud:4566/

