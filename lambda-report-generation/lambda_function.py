import json
import boto3
import os
from datetime import datetime

s3 = boto3.client('s3')
BUCKET = os.environ.get('REPORTS_BUCKET', 'my-app-reports-storage')


def lambda_handler(event, context):
    detail = event.get('detail', {})

    report_content = (
        "User Report\n"
        "------------\n"
        f"Name: {detail.get('name')}\n"
        f"Email: {detail.get('email')}\n"
        f"Created: {detail.get('createdAt')}\n"
    )

    key = f"reports/{detail.get('userId')}-{datetime.utcnow().timestamp()}.txt"
    s3.put_object(Bucket=BUCKET, Key=key, Body=report_content)

    return {'statusCode': 200, 'body': json.dumps({'reportKey': key})}
