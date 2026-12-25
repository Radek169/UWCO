import json
import boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table("Lab4-Requests-StudentR")


def lambda_handler(event, context):
    for record in event["Records"]:
        message = json.loads(record["body"])
        request_id = message["requestId"]
        print(f"START requestId={request_id}")

        item = table.get_item(
            Key={"requestId": request_id},
            ConsistentRead=True,
        ).get("Item")

        if not item:
            raise ValueError("Request not found")

        if item["status"] == "COMPLETED":
            print(
                f"SKIPPED_DUPLICATE requestId={request_id} "
                f"decision={item.get('decision')}"
            )
            continue

        decision = "ACCEPTED"

        try:
            table.update_item(
                Key={"requestId": request_id},
                UpdateExpression="SET #s = :completed, decision = :d",
                ConditionExpression="#s = :pending",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={
                    ":completed": "COMPLETED",
                    ":pending": "PENDING",
                    ":d": decision,
                },
            )
            print(
                f"COMPLETED requestId={request_id} "
                f"decision={decision}"
            )

        except ClientError as error:
            if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise

            current = table.get_item(
                Key={"requestId": request_id},
                ConsistentRead=True,
            ).get("Item")

            if current and current["status"] == "COMPLETED":
                print(
                    f"SKIPPED_DUPLICATE requestId={request_id} "
                    f"decision={current.get('decision')}"
                )
            else:
                raise

    return {"result": "OK"}
