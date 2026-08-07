# AWS Serverless Event-Driven Application

A serverless, event-driven AWS application that provides user registration through an HTTP API, stores user data in DynamoDB, and asynchronously processes business events using Amazon EventBridge and multiple AWS Lambda functions.

The architecture also integrates Amazon SES for email notifications, Amazon S3 for report/object storage, CloudWatch for logging and monitoring, and optionally Amazon EFS and EC2/EBS for shared storage and background workloads.

---

## 🏗️ Architecture

```text
                         Internet
                             │
                             ▼
                    ┌─────────────────┐
                    │   API Gateway   │
                    │   HTTP API      │
                    │  POST /users    │
                    └────────┬────────┘
                             │
                             ▼
                ┌─────────────────────────┐
                │ Lambda                  │
                │ main-business-logic     │
                └───────────┬─────────────┘
                            │
                 ┌──────────┴──────────┐
                 ▼                     ▼
          ┌─────────────┐      ┌────────────────┐
          │  DynamoDB   │      │  EventBridge   │
          │ UsersTable  │      │  default bus   │
          └─────────────┘      └───────┬────────┘
                                       │
                 ┌─────────────────────┼─────────────────────┐
                 │                     │                     │
                 ▼                     ▼                     ▼
        ┌────────────────┐    ┌────────────────┐    ┌────────────────┐
        │ email-         │    │ report-        │    │ audit-         │
        │ notification   │    │ generation     │    │ logging        │
        │ Lambda         │    │ Lambda         │    │ Lambda         │
        └───────┬────────┘    └───────┬────────┘    └───────┬────────┘
                │                     │                     │
                ▼                     ▼                     ▼
           Amazon SES            Amazon S3              CloudWatch
            Email                 Reports                 Logs
```

---

# ☁️ AWS Services

The project uses the following AWS services:

| Service     | Purpose                                         |
| ----------- | ----------------------------------------------- |
| API Gateway | Exposes the REST/HTTP API                       |
| Lambda      | Runs the application logic and event processors |
| DynamoDB    | Stores user data                                |
| EventBridge | Provides event-driven communication             |
| SES         | Sends email notifications                       |
| S3          | Stores reports and application objects          |
| IAM         | Controls permissions                            |
| CloudWatch  | Logging, monitoring, and alarms                 |
| EFS         | Optional shared file system                     |
| EC2         | Optional background workloads                   |
| EBS         | Optional persistent block storage               |

---

# 1. DynamoDB

Create a DynamoDB table for storing users.

### Configuration

Go to:

**AWS Console → DynamoDB → Tables → Create table**

Use:

```text
Table name: UsersTable
Partition key: userId
Type: String
Capacity mode: On-demand
```

Then click **Create table**.

---

# 2. S3 Buckets

Create two private S3 buckets.

### Bucket 1 — Object Storage

```text
my-app-object-storage
```

Used for:

* Application files
* Images
* Uploaded objects

### Bucket 2 — Reports

```text
my-app-reports-storage
```

Used for:

* Generated reports
* Application-generated files

### Security

For both buckets:

```text
Block all public access = ON
```

The application should access the buckets through IAM permissions instead of making the buckets public.

---

# 3. Amazon SES

Amazon SES is used by the `email-notification` Lambda to send email notifications.

Go to:

**AWS Console → Amazon SES → Verified identities**

Choose:

**Create identity → Email address**

Verify the sender email address.

### SES Sandbox

If the SES account is still in **Sandbox mode**, both the sender and recipients must be verified.

For example:

```text
Sender:
menna.kamel.k10@gmail.com

Recipient 1:
scorpion1211@gmail.com

Recipient 2:
<another-verified-email>
```

If you want to send emails to arbitrary users without verifying every recipient, request **Production Access** for Amazon SES.

### Important

SES identities are **Region-specific**.

If Lambda uses:

```text
us-east-1
```

make sure the SES identities are also verified in:

```text
US East (N. Virginia) / us-east-1
```

---

# 4. IAM Role for Lambda

Create one IAM execution role for the Lambda functions.

Go to:

**IAM → Roles → Create role**

### Configuration

```text
Trusted entity:
AWS Service

Use case:
Lambda

Role name:
LambdaExecutionRole
```

Attach:

```text
AWSLambdaBasicExecutionRole
```

This allows Lambda to write logs to CloudWatch.

---

## Custom IAM Policy

Add the custom inline policy from:

```text
iam-policy-example.json
```

Before using the policy, replace:

```text
REGION
ACCOUNT_ID
```

with your actual AWS Region and Account ID.

The policy should follow the **principle of least privilege**.

Avoid using policies such as:

```text
AdministratorAccess
AmazonDynamoDBFullAccess
AmazonS3FullAccess
AmazonSESFullAccess
```

unless they are genuinely required.

---

# 5. Lambda — Main Business Logic

Create the main Lambda function.

Go to:

**Lambda → Create function**

Use:

```text
Function name:
main-business-logic

Runtime:
Python 3.12

Execution role:
LambdaExecutionRole
```

Upload:

```text
lambda-main-business-logic/lambda_function.py
```

---

## Environment Variables

Go to:

**Configuration → Environment variables**

Add:

```text
TABLE_NAME = UsersTable
EVENT_BUS_NAME = default
```

The Lambda is responsible for:

1. Receiving the API request.
2. Validating the request.
3. Creating a user ID.
4. Saving the user in DynamoDB.
5. Publishing a user-created event to EventBridge.
6. Returning a response to the API client.

---

# 6. API Gateway

Create an HTTP API.

Go to:

**API Gateway → Create API → HTTP API**

Create the route:

```text
POST /users
```

Integration:

```text
Lambda → main-business-logic
```

---

## API Configuration

Configure:

```text
Method:
POST

Route:
/users

Integration:
main-business-logic
```

Enable logging where applicable and configure throttling/rate limits according to your workload.

---

## Authentication

Authentication is optional for the basic lab.

For a production application, consider:

* Amazon Cognito JWT Authorizer
* IAM Authorization
* Another trusted authentication provider

After deployment, API Gateway provides an **Invoke URL**.

---

# 7. Amazon EventBridge

EventBridge is used to decouple the main business logic from downstream processing.

Create three EventBridge rules.

Go to:

**EventBridge → Rules → Create rule**

Use:

```text
Event bus:
default
```

Create three rules:

```text
user-email-notification
user-report-generation
user-audit-logging
```

Use the event pattern from:

```text
eventbridge-rule-pattern.json
```

---

## EventBridge Targets

Configure the rules as follows:

| Rule                      | Target               |
| ------------------------- | -------------------- |
| `user-email-notification` | `email-notification` |
| `user-report-generation`  | `report-generation`  |
| `user-audit-logging`      | `audit-logging`      |

This creates an asynchronous event-driven workflow.

---

# 8. Lambda — Email Notification

Create:

```text
Function name:
email-notification

Runtime:
Python 3.12

Execution role:
LambdaExecutionRole
```

Upload:

```text
lambda-email-notification/lambda_function.py
```

---

## Environment Variables

Configure:

```text
SENDER_EMAIL = <verified-sender-email>
USER1_EMAIL = <verified-recipient-1>
USER2_EMAIL = <verified-recipient-2>
```

For example:

```text
SENDER_EMAIL = menna.kamel.k10@gmail.com
USER1_EMAIL = scorpion1211@gmail.com
USER2_EMAIL = another-verified-email@gmail.com
```

The Lambda can send the same notification to both recipients:

```python
Destination={
    "ToAddresses": [
        USER1_EMAIL,
        USER2_EMAIL
    ]
}
```

### Important

The two recipient emails must be verified in SES while the account is in Sandbox mode.

---

# 9. Lambda — Report Generation

Create:

```text
Function name:
report-generation

Runtime:
Python 3.12

Execution role:
LambdaExecutionRole
```

Upload:

```text
lambda-report-generation/lambda_function.py
```

Add:

```text
REPORTS_BUCKET = my-app-reports-storage
```

The Lambda receives the EventBridge event and generates a report.

The resulting report is stored in:

```text
my-app-reports-storage
```

---

# 10. Lambda — Audit Logging

Create:

```text
Function name:
audit-logging

Runtime:
Python 3.12

Execution role:
LambdaExecutionRole
```

Upload:

```text
lambda-audit-logging/lambda_function.py
```

The function records important application events.

Logs are automatically sent to:

```text
Amazon CloudWatch Logs
```

---

## CloudWatch Alarm

Create an alarm for Lambda errors.

Go to:

**CloudWatch → Alarms → Create alarm**

Select the Lambda:

```text
audit-logging
```

Monitor:

```text
Errors
```

Configure an SNS notification if you want to receive an alert when errors exceed your chosen threshold.

---

# 11. EFS — Optional

Amazon EFS is optional.

Use it when multiple resources or Lambda functions need shared persistent file storage.

Go to:

**EFS → Create file system**

The EFS file system must be configured for the VPC where it will be used.

---

## Lambda + EFS

If Lambda needs to access EFS:

1. Configure the Lambda to run inside the VPC.
2. Create EFS mount targets.
3. Configure security groups.
4. Create an EFS Access Point.
5. Attach the Access Point to the Lambda.

Do not add Lambda to a VPC just for EFS unless EFS is actually required, because VPC configuration adds networking considerations.

---

# 12. EC2 + EBS — Optional

EC2 and EBS are optional for background workloads that require a persistent server.

Go to:

**EC2 → Launch instance**

Choose:

```text
AMI:
Amazon Linux

Instance type:
Based on workload requirements
```

Attach an additional EBS volume if persistent block storage is required.

For example:

```text
EC2
 │
 └── EBS
      └── Persistent application data
```

---

## EC2 + EFS

If EC2 needs to access the shared EFS file system:

1. Create an EFS mount target.
2. Configure security groups.
3. Mount EFS from the EC2 instance.
4. Mount it to the required directory.

---

# 🧪 Testing

After all components are deployed, test the API.

Replace:

```text
YOUR_API_ID
REGION
```

with your actual API Gateway values.

Example:

```bash
curl -X POST \
  https://YOUR_API_ID.execute-api.REGION.amazonaws.com/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ahmed",
    "email": "test@example.com"
  }'
```

---

# 🔄 Expected Flow

When the request is received:

```text
Client
  │
  │ POST /users
  ▼
API Gateway
  │
  ▼
main-business-logic Lambda
  │
  ├──────────────► DynamoDB
  │                 │
  │                 └── User stored
  │
  └──────────────► EventBridge
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
       Email         Report       Audit
       Lambda        Lambda       Lambda
          │            │            │
          ▼            ▼            ▼
         SES           S3        CloudWatch
          │
          ├────► User 1
          │
          └────► User 2
```

---

# ✅ Expected Results

After a successful API request, you should see:

### DynamoDB

A new item should appear in:

```text
UsersTable
```

with a generated:

```text
userId
```

---

### EventBridge

A user-created event should be published to:

```text
default event bus
```

The EventBridge rules should trigger the three Lambda functions.

---

### SES

The `email-notification` Lambda should send the notification to:

```text
USER1_EMAIL
USER2_EMAIL
```

Both recipients must be verified if SES is still in Sandbox mode.

---

### S3

The report generated by:

```text
report-generation
```

should appear inside:

```text
my-app-reports-storage
```

---

### CloudWatch

The `audit-logging` Lambda should generate logs in:

```text
CloudWatch Logs
```

---

# 🔐 Security Best Practices

* Keep S3 buckets private.
* Enable Block Public Access on S3.
* Use IAM least privilege.
* Avoid `*` permissions where possible.
* Do not hard-code AWS credentials.
* Store configuration in Lambda environment variables.
* Use Secrets Manager for sensitive secrets.
* Enable CloudWatch monitoring and alarms.
* Use API authentication for production applications.
* Configure API throttling/rate limiting.
* Keep SES identities verified.
* Use HTTPS through API Gateway.
* Avoid unnecessary Lambda VPC configuration.

---

# 📁 Project Structure

Recommended repository structure:

```text
aws-serverless-app/
│
├── README.md
│
├── iam-policy-example.json
├── eventbridge-rule-pattern.json
│
├── lambda-main-business-logic/
│   └── lambda_function.py
│
├── lambda-email-notification/
│   └── lambda_function.py
│
├── lambda-report-generation/
│   └── lambda_function.py
│
└── lambda-audit-logging/
    └── lambda_function.py
```

---

# 🎯 Project Goals

This project demonstrates:

* AWS Lambda
* API Gateway
* DynamoDB
* EventBridge
* Amazon SES
* Amazon S3
* IAM
* CloudWatch
* Event-driven architecture
* Serverless architecture
* Asynchronous processing
* Least-privilege security
* Optional EFS integration
* Optional EC2/EBS integration

The architecture separates the main business operation from email, reporting, and auditing workloads, making the application more loosely coupled and easier to scale.
