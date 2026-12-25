# Lab 5 — SQS i Lambda Worker

## Konfiguracja

- Wariant: zamówienia (Orders), scenariusz normal.
- Region: Europe (Stockholm), eu-north-1.
- API Gateway: Lab4-API-StudentR, POST /requests i GET /requests/{id}.
- Lambda API: Lab4-Requests-StudentR, Python 3.12.
- DynamoDB: Lab4-Requests-StudentR, klucz requestId (String).
- Kolejka Standard SQS: Lab5-Requests-Queue-StudentR, SSE-SQS, visibility timeout 60 s.
- Lambda Worker: Lab5-Worker-StudentR, Python 3.12, timeout 10 s, pamięć 128 MB.
- Trigger SQS: podczas pierwszej próby Disabled, następnie Enabled (pozostawiony włączony).
- Rola API: Lab4-Lambda-Role, dotychczasowe polityki Lab4-DynamoDB-StudentR i AWSLambdaBasicExecutionRole oraz nowa polityka inline Lab5-API-Policy-StudentR.
- Rola Workera: Lab5-Worker-Role, Lab5-Worker-Policy-StudentR i AWSLambdaBasicExecutionRole.

## Działanie

API Gateway → Lambda API → DynamoDB (PENDING) → SQS → Lambda Worker → DynamoDB (COMPLETED).

POST zapisuje zlecenie warunkowo, aby nie nadpisać rekordu o istniejącym requestId. W kolejce zapisywana jest wiadomość zawierająca requestId. HTTP 202 jest zwracane dopiero po pomyślnym send_message. W przypadku błędu wysyłki API zwraca 503 i klient może ponowić identyczne żądanie z tym samym requestId. GET odczytuje aktualny stan z DynamoDB.

Worker pobiera rekord i zapisuje decyzję ACCEPTED (uproszczona reguła dla poprawnego zlecenia) oraz status COMPLETED. Warunkowa aktualizacja DynamoDB dopuszcza zapis tylko ze stanu PENDING. Ponowna dostawa po zakończeniu skutkuje logiem SKIPPED_DUPLICATE bez zmiany decyzji. Nieoczekiwany wyjątek przerywa obsługę partii, umożliwiając ponowienie; nie zaimplementowano częściowej odpowiedzi batchItemFailures ani DLQ. W przypadku konfliktu dwóch zapisów Worker ponownie odczytuje stan.

Identyczny POST dla COMPLETED zwraca 200 z istniejącym wynikiem. Kod przewiduje 409 przy konflikcie danych tego samego ID i przejście starszych rekordów DRAFT do PENDING.

## Testy z 25.12.2026 (UTC)

| Próba | ID (końcówka) | Wynik |
| --- | --- | --- |
| POST bez uprawnień API do SQS | 0005 | 503, Queue unavailable |
| GET po błędzie | 0005 | 200, PENDING |
| POST po dodaniu uprawnień (ten sam ID) | 0005 | 202, PENDING |
| POST nowego zlecenia przy wyłączonym triggerze | 0006 | 202, PENDING |
| GET przy wyłączonym triggerze | 0006 | 200, PENDING |
| GET po włączeniu triggera | 0006 | 200, COMPLETED, ACCEPTED |
| Identyczny POST po zakończeniu | 0006 | 200, COMPLETED, ACCEPTED |
| Niezależne ponowne wysłanie wiadomości do SQS | 0006 | SQS przyjęło wiadomość, Worker: SKIPPED_DUPLICATE |
| GET po duplikacie | 0006 | 200, COMPLETED, ACCEPTED |

CloudWatch potwierdził też zakończenie zlecenia 0005 po bezpiecznym ponowieniu. Szczegóły: [testy HTTP](dowody/http-tests.txt), [logi Workera](dowody/cloudwatch-logs.txt).

## Pliki i odtworzenie

- [Kod API](api/lambda_function.py) i [nowa polityka API](api/iam-policy.json).
- [Kod Workera](worker/lambda_function.py) i [polityka Workera](worker/iam-policy.json).
- Kod źródłowy został odtworzony z wersji omawianej podczas wdrożenia; formatowanie może różnić się od kodu w konsoli AWS. ACCOUNT_ID zastąpiono znacznikiem w kodzie API i politykach IAM. Przed ewentualnym wdrożeniem należy go zastąpić własnym numerem konta.
- W testach używano Invoke URL z Lab 4; nie publikujemy działającego adresu w plikach tekstowych.
- Uzupełniające screenshoty wyników znajdują się w folderze dowody po ich dodaniu do repozytorium.

Ograniczenia: wykonano test sekwencyjny duplikatu, nie test współbieżności ani osobny test konfliktu 409 w Lab 5. Symulacja 503 polegała na braku prawa wysłania do SQS, a nie rzeczywistej awarii AWS. Ponowienie POST w PENDING może dodać kolejną wiadomość do SQS; Worker zapewnia idempotencję końcowego zapisu.

Instrukcja: https://github.com/valdemarcz/UWB/blob/main/lab-05-sqs-lambda.md
