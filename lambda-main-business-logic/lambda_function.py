import json
import boto3
import uuid
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ.get('TABLE_NAME', 'UsersTable'))
eventbridge = boto3.client('events')

EVENT_BUS_NAME = os.environ.get('EVENT_BUS_NAME', 'default')


def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body', '{}'))

        user_id = str(uuid.uuid4())
        item = {
            'userId': user_id,
            'name': body.get('name'),
            'email': body.get('email'),
            'createdAt': datetime.utcnow().isoformat()
        }
        table.put_item(Item=item)

        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'myapp.userservice',
                    'DetailType': 'UserCreated',
                    'Detail': json.dumps(item),
                    'EventBusName': EVENT_BUS_NAME
                }
            ]
        )

        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'message': 'User created', 'userId': user_id})
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
