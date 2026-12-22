import json
import boto3
import uuid

table = boto3.resource("dynamodb").Table(
    "Lab4-Requests-StudentR"
)


def response(code, body):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }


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
                or not isinstance(sku, str)
                or not sku.strip()
                or type(quantity) is not int
                or quantity <= 0
            ):
                raise ValueError()

        except (ValueError, KeyError, TypeError, AttributeError):
            return response(400, {
                "error": "Invalid request data"
            })

        existing = table.get_item(
            Key={"requestId": request_id},
            ConsistentRead=True
        ).get("Item")

        result = {
            "requestId": request_id,
            "statusUrl": f"/requests/{request_id}"
        }

        if existing:
            if (
                existing["payload"] != payload
                or existing["scenario"] != scenario
            ):
                return response(409, {
                    "error": "Request conflict"
                })

            return response(200, result)

        table.put_item(Item={
            "requestId": request_id,
            "scenario": scenario,
            "payload": payload,
            "status": "DRAFT",
            "apiVersion": "1.0"
        })

        return response(201, result)

    if route == "GET /requests/{id}":
        request_id = event["pathParameters"]["id"]

        item = table.get_item(
            Key={"requestId": request_id},
            ConsistentRead=True
        ).get("Item")

        if not item:
            return response(404, {
                "error": "Request not found"
            })

        return response(200, {
            "requestId": item["requestId"],
            "status": item["status"],
            "apiVersion": item["apiVersion"]
        })

    return response(404, {"error": "Route not found"})
