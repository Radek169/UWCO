# Lab 4 — HTTP API i DynamoDB

## Konfiguracja

- Wariant: zamówienia (Orders).
- Region: Europe (Stockholm), eu-north-1.
- DynamoDB: `Lab4-Requests-StudentR`, klucz główny `requestId` (String), bez sort key.
- Lambda: `Lab4-Requests-StudentR`, Python 3.12.
- Rola: `Lab4-Lambda-Role`, polityki `Lab4-DynamoDB-StudentR` oraz `AWSLambdaBasicExecutionRole`.
- API Gateway: `Lab4-API-StudentR`, HTTP API, integracja Lambda v2.0, etap $default z auto-deploy.
- Trasy: POST /requests oraz GET /requests/{id}.

## Działanie

POST zapisuje nowe zamówienie ze statusem DRAFT oraz apiVersion 1.0. Identyczne ponowienie zwraca 200, konflikt danych 409, a nieprawidłowe dane 400. GET odczytuje status istniejącego zamówienia lub zwraca 404.

## Wyniki testów 22.12.2026

| Próba | Wynik w konsoli Lambda | Wynik przez HTTP API |
| --- | --- | --- |
| Nowe zamówienie | 201 | 201 |
| Odczyt zamówienia | 200 | 200 |
| Identyczne ponowienie POST | 200 | Nie testowano przez HTTP |
| Zmieniony payload przy tym samym ID | 409 | Nie testowano przez HTTP |
| Ujemna quantity | 400 | Nie testowano przez HTTP |
| Nieistniejące ID | 404 | 404 |

W DynamoDB potwierdzono zapis zamówienia i brak dodatkowego rekordu po powtórzeniu identycznego żądania. W CloudWatch widoczne są wpisy START, END i REPORT.

- [Zapis prób HTTP](dowody/http-tests.txt)
- [Fragment logu CloudWatch](dowody/cloudwatch-logs.txt)
- [Kod funkcji](lambda_function.py)
- [Polityka IAM](iam-policy.json) — numer konta zastąpiono przez ACCOUNT_ID. Przed zastosowaniem polityki należy wstawić właściwy numer konta AWS.

Kod przedstawia wersję wdrożoną i sprawdzoną w opisanych testach; nie zabezpiecza jeszcze atomowo zapisu przy równoczesnych żądaniach z tym samym ID. Nie wykonywano testów współbieżności. Publiczny adres API nie jest publikowany w dokumentacji; do ponownych prób należy ustawić API_URL na własny Invoke URL.

Instrukcja: https://github.com/valdemarcz/UWB/blob/main/lab-04-api-dynamodb.md
