import json
import os
import boto3


def increment_counter(table):
    response = table.update_item(
        Key={"id": "visitors"},
        UpdateExpression="ADD #count :increment",
        ExpressionAttributeNames={"#count": "count"},
        ExpressionAttributeValues={":increment": 1},
        ReturnValues="UPDATED_NEW",
    )

    return int(response["Attributes"]["count"])


def lambda_handler(event, context):
    try:
        dynamodb = boto3.resource(
            "dynamodb", region_name=os.environ.get("AWS_REGION", "ap-south-1")
        )

        table = dynamodb.Table(os.environ["TABLE_NAME"])
        count = increment_counter(table)

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"count": count}),
        }

    except Exception:
        print("Error updating visitor counter")

        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"message": "Internal server error"}),
        }
