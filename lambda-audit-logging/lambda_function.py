import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    detail = event.get('detail', {})
    logger.info(f"AUDIT LOG: {json.dumps(detail)}")
    # CloudWatch Logs will automatically capture this log because the
    # Lambda execution role includes AWSLambdaBasicExecutionRole.
    return {'statusCode': 200}
