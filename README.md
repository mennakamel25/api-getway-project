
### 1. DynamoDB
1. روح **DynamoDB → Create table**
2. Table name: `UsersTable`
3. Partition key: `userId` (String)
4. Capacity mode: **On-demand**
5. Create table

### 2. S3 Buckets
اعمل bucket-ين:
- `my-app-object-storage` (لتخزين الملفات/الصور)
- `my-app-reports-storage` (لتخزين التقارير)

كل bucket: خليه **Block all public access = ON** (أفضل ممارسة أمنية).

### 3. SES (Email Service)
1. **SES → Verified identities → Create identity**
2. اعمل verify لإيميل الـ sender
3. لو الحساب لسه في **Sandbox mode**: لازم تعمل verify لأي recipient هتبعتله، أو تطلب **production access** من AWS Support

### 4. IAM Role للـ Lambda
1. **IAM → Roles → Create role**
2. Trusted entity: **Lambda**
3. اسم الـ role: `LambdaExecutionRole`
4. ابدأ بـ `AWSLambdaBasicExecutionRole` (managed policy)
5. بعد كده أضف **inline policy** مخصصة من ملف `iam-policy-example.json` المرفق (استبدل `REGION` و `ACCOUNT_ID` بالقيم الحقيقية)

> ملحوظة: الملف اللي بعتهولك فيه IAM policy مضبوطة (least privilege) بدل استخدام FullAccess policies اللي مش آمنة في production.

### 5. Lambda #1: main-business-logic
1. **Lambda → Create function**
2. Name: `main-business-logic`
3. Runtime: **Python 3.12**
4. Execution role: `LambdaExecutionRole`
5. ارفع كود `lambda-main-business-logic/lambda_function.py`
6. من **Configuration → Environment variables** ضيف:
   - `TABLE_NAME` = `UsersTable`
   - `EVENT_BUS_NAME` = `default`

### 6. API Gateway
1. **API Gateway → Create API → HTTP API** (أرخص وأبسط)
2. Route: `POST /users`
3. Integration: اربطها بـ Lambda `main-business-logic`
4. من **Stages** فعّل:
   - Throttling (Rate & Burst limits)
   - Logging (اربطه بـ CloudWatch)
5. (اختياري) أضف **Authorizer**: JWT (Cognito) أو IAM auth للـ authentication
6. Deploy API وخد الـ Invoke URL

### 7. EventBridge Rules (3 rules)
1. **EventBridge → Rules → Create rule** (كررها 3 مرات، rule لكل Lambda فرعي)
2. Event bus: `default`
3. Event pattern: استخدم محتوى ملف `eventbridge-rule-pattern.json` المرفق
4. Target لكل rule:
   - Rule 1 → Lambda `email-notification`
   - Rule 2 → Lambda `report-generation`
   - Rule 3 → Lambda `audit-logging`

### 8. Lambda #2: email-notification
1. Create function: Python 3.12، نفس الـ role
2. ارفع كود `lambda-email-notification/lambda_function.py`
3. Environment variable: `SENDER_EMAIL` = الإيميل اللي عملتله verify في SES
4. اربطها كـ target للـ Rule الخاص بالإيميل (خطوة 7)

### 9. Lambda #3: report-generation
1. Create function: Python 3.12، نفس الـ role
2. ارفع كود `lambda-report-generation/lambda_function.py`
3. Environment variable: `REPORTS_BUCKET` = `my-app-reports-storage`
4. اربطها كـ target للـ Rule الخاص بالتقارير

### 10. Lambda #4: audit-logging
1. Create function: Python 3.12، نفس الـ role
2. ارفع كود `lambda-audit-logging/lambda_function.py`
3. اربطها كـ target للـ Rule الخاص بالـ audit
4. **CloudWatch → Alarms → Create alarm** على metric الـ Errors بتاع الـ Lambda ده (أو أي Lambda تاني) عشان تتنبه لو حصل مشاكل

### 11. EFS (Shared File System) — اختياري
1. **EFS → Create file system**
2. لازم يكون في نفس الـ VPC بتاع الموارد اللي هتستخدمه
3. لو هتربطه بـ Lambda: لازم تحط الـ Lambda جوه VPC وتضيف **EFS Access Point** من إعدادات الـ Lambda (tab: Configuration → File systems)

### 12. EC2 + EBS — اختياري (للـ background jobs)
1. **EC2 → Launch instance**
2. اختار AMI مناسب (Amazon Linux مثلاً) + instance type
3. أضف **EBS volume** إضافي لو محتاج persistent storage
4. لو محتاج EC2 يشارك ملفات مع EFS: mount الـ EFS على الـ instance بعد الإقلاع (mount target لازم يكون في نفس الـ subnet/VPC)

---

## الاختبار
بعد التنفيذ، جرب الـ API بـ curl أو Postman:

```bash
curl -X POST https://YOUR_API_ID.execute-api.REGION.amazonaws.com/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Ahmed", "email": "test@example.com"}'
```

المفروض تشوف:
- Item جديد في DynamoDB
- Event في EventBridge
- إيميل مرسل عبر SES (لو الإيميل verified)
- ملف تقرير في S3
- Log في CloudWatch من Lambda الـ audit

---

