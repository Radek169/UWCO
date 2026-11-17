import html

import boto3
from botocore.config import Config

s3 = boto3.client(
    "s3",
    endpoint_url="http://s3.localhost.localstack.cloud:4566",
    region_name="us-east-1",
    config=Config(s3={"addressing_style": "path"}),
)


def handler(event, context):
    params = event.get("queryStringParameters") or {}
    imie = params.get("imie") or ""

    if not imie.strip():
        return {
            "statusCode": 400,
            "headers": {
                "Content-Type": "text/plain; charset=utf-8"
            },
            "body": "Podaj imie w adresie, np. ?imie=Ola",
        }

    response = s3.get_object(
        Bucket="raport-szablony",
        Key="template.html",
    )
    template = response["Body"].read().decode("utf-8-sig")
    page = template.replace("{{IMIE}}", html.escape(imie))

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "text/html; charset=utf-8"
        },
        "body": page,
    }
