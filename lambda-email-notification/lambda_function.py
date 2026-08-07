import json
import boto3
import os

ses = boto3.client("ses")

SENDER_EMAIL = os.environ["SENDER_EMAIL"]
USER1_EMAIL = os.environ["USER1_EMAIL"]
USER2_EMAIL = os.environ["USER2_EMAIL"]


def lambda_handler(event, context):

    print("Sender:", SENDER_EMAIL)
    print("User 1:", USER1_EMAIL)
    print("User 2:", USER2_EMAIL)

    response = ses.send_email(
        Source=SENDER_EMAIL,
        Destination={
            "ToAddresses": [
                USER1_EMAIL,
                USER2_EMAIL
            ]
        },
        Message={
            "Subject": {
                "Data": "Welcome!"
            },
            "Body": {
                "Text": {
                    "Data": "Welcome! Your account was created successfully."
                }
            }
        }
    )

    print("SES Response:", response)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Email sent successfully",
            "messageId": response["MessageId"]
        })
    }