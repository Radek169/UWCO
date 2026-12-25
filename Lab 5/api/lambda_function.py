import json
import boto3
import uuid
from botocore.exceptions import ClientError, BotoCoreError

table = boto3.resource("dynamodb").Table("Lab4-Requests-StudentR")
sqs = boto3.client("sqs")
QUEUE_URL = (
    "https://sqs.eu-north-1.amazonaws.com/"
    "ACCOUNT_ID/Lab5-Requests-Queue-StudentR"
)


def response(code, body):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def get_item(request_id):
    return table.get_item(
        Key={"requestId": request_id}, ConsistentRead=True
    ).get("Item")


def result(item):
    request_id = item["requestId"]
    body = {
        "requestId": request_id,
        "status": item["status"],
        "apiVersion": item["apiVersion"],
        "statusUrl": f"/requests/{request_id}",
    }
    if "decision" in item:
        body["decision"] = item["decision"]
    return body


def lambda_handler(event, context):
    route = event.get("routeKey")
    if route == "POST /requests":
        try:
            data = json.loads(event.get("body") or "")
            request_id = data["requestId"]
            uuid.UUID(request_id)
            scenario = data["scenario"]
            payload = data["payload"]
            sku = payload["sku"]
            quantity = payload["quantity"]
            if (
                scenario != "normal"
                or not isinstance(payload, dict)
                or set(payload) != {"sku", "quantity"}
                or not isinstance(sku, str)
                or not sku.strip()
                or type(quantity) is not int
                or quantity <= 0
            ):
                raise ValueError()
        except (ValueError, KeyError, TypeError, AttributeError):
            return response(400, {"error": "Invalid request data"})

        item = {
            "requestId": request_id,
            "scenario": scenario,
            "payload": payload,
            "status": "PENDING",
            "apiVersion": "1.0",
        }
        try:
            table.put_item(
                Item=item,
                ConditionExpression="attribute_not_exists(requestId)",
            )
        except ClientError as error:
            if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            item = get_item(request_id)
            if item["payload"] != payload or item["scenario"] != scenario:
                return response(409, {"error": "Request conflict"})
            if item["status"] == "COMPLETED":
                print(f"COMPLETED_ALREADY requestId={request_id}")
                return response(200, result(item))
            if item["status"] == "DRAFT":
                try:
                    table.update_item(
                        Key={"requestId": request_id},
                        UpdateExpression="SET #s = :pending",
                        ConditionExpression="#s = :draft",
                        ExpressionAttributeNames={"#s": "status"},
                        ExpressionAttributeValues={
                            ":pending": "PENDING",
                            ":draft": "DRAFT",
                        },
                    )
                except ClientError as error:
                    if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
                        raise
                item = get_item(request_id)
                if item["status"] == "COMPLETED":
                    return response(200, result(item))

        print(f"PENDING requestId={request_id}")
        try:
            sqs.send_message(
                QueueUrl=QUEUE_URL,
                MessageBody=json.dumps({"requestId": request_id}),
            )
        except (ClientError, BotoCoreError) as error:
            print(f"SQS_ERROR requestId={request_id}: {error}")
            return response(503, {
                "requestId": request_id,
                "error": "Queue unavailable. Retry with same ID.",
            })
        print(f"ACCEPTED requestId={request_id}")
        return response(202, result(item))

    if route == "GET /requests/{id}":
        request_id = event["pathParameters"]["id"]
        item = get_item(request_id)
        if not item:
            return response(404, {"error": "Request not found"})
        return response(200, result(item))

    return response(404, {"error": "Route not found"})
