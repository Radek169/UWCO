import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")
sts = boto3.client("sts")
BUCKET = "uwb-lab3-studentr-2026"


def lambda_handler(event, context):
    results = {
        "identity": sts.get_caller_identity()["Arn"],
        "tests": []
    }
    for key in ["studentr/input/orders.csv", "control/control.txt"]:
        try:
            response = s3.get_object(Bucket=BUCKET, Key=key)
            content = response["Body"].read().decode("utf-8")
            results["tests"].append({
                "file": key, "result": "SUCCESS", "content": content
            })
        except ClientError as error:
            results["tests"].append({
                "file": key, "result": error.response["Error"]["Code"]
            })
    return results
