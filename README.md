# button-clicker-aws

![Alt text](docs/screenshots/hosted-website.png)
![Alt text](docs/screenshots/click.png)
![Alt text](docs/screenshots/successful-click.png)
![Alt text](docs/screenshots/dynamodb-item.png)

`button-clicker-aws` is a small end-to-end AWS learning project that stores browser button clicks in DynamoDB through a simple serverless backend.

Architecture:

`Browser / S3 Website -> API Gateway HTTP API -> Lambda -> DynamoDB`

The project is intentionally small and honest about its scope. It demonstrates the core path from a static frontend to a serverless backend without adding production extras such as auth, CloudFront, CI/CD, or custom domains.

## What This Project Demonstrates

- AWS SAM / CloudFormation infrastructure for a small serverless app
- API Gateway HTTP API with a `POST /click` route
- Python Lambda request parsing, validation, and JSON responses
- DynamoDB writes using `click_id` as the primary key
- Browser frontend integration with `fetch`
- Demo CORS configuration for browser access
- S3 static website hosting for the frontend
- Frontend config separation with committed `frontend/config.example.js` and local `frontend/config.js`
- Local pytest coverage that does not call real AWS services
- Small deployment helper scripts for frontend config and S3 upload
- Cleanup and cost awareness with `sam delete` and budget-alert reminders

## Project Summary

The frontend is a plain HTML/CSS/JavaScript page with a single button. When clicked, it sends a JSON request to the deployed API. API Gateway invokes a Lambda function, Lambda validates the request and writes a click event to DynamoDB, and the frontend shows the returned `click_id`.

The same frontend can be used locally or uploaded to an S3 static website bucket.

## Project Layout

```text
button-clicker-aws/
├── README.md
├── CHANGELOG.md
├── template.yaml
├── src/
│   └── app.py
├── frontend/
│   ├── index.html
│   ├── config.example.js
│   └── config.js          # local only, ignored
├── scripts/
│   ├── write_frontend_config.sh
│   └── deploy_frontend_to_s3.sh
├── tests/
│   └── test_app.py
├── docs/
│   ├── architecture.md
│   ├── deployment-smoke-test.md
│   ├── final-evidence.md
│   └── screenshots/
├── Makefile
├── requirements.txt
├── requirements-dev.txt
└── .gitignore
```

## Setup And Usage

### 1. Configure AWS CLI

Use your normal AWS CLI setup. For example:

```bash
aws configure --profile your-profile
export AWS_PROFILE=your-profile
export AWS_DEFAULT_REGION=eu-central-1
```

Do not commit credentials, access keys, or secrets.

### 2. Create a local Python environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

### 3. Run local tests

```bash
.venv/bin/pytest -q
```

### 4. Validate and build the SAM stack

```bash
sam validate --region eu-central-1
sam build
```

### 5. Deploy the stack

The first deploy creates real AWS resources. Keep your budget alert active.

```bash
sam deploy --guided --region eu-central-1
```

Later deploys can usually use:

```bash
sam deploy
```

### 6. Generate frontend config

Create local deployment config for the frontend:

```bash
cp frontend/config.example.js frontend/config.js
```

Or generate it directly from CloudFormation outputs:

```bash
./scripts/write_frontend_config.sh
```

`frontend/config.js` is local deployment config. It should not contain secrets, but it should not be committed.

### 7. Upload the frontend to S3

```bash
./scripts/deploy_frontend_to_s3.sh
```

This uploads:

- `frontend/index.html`
- `frontend/config.js`

### 8. Find the website URL

Get the CloudFormation outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name button-clicker-aws \
  --region eu-central-1 \
  --query "Stacks[0].Outputs"
```

Look for:

- `ClickApiUrl`
- `FrontendBucketName`
- `FrontendWebsiteUrl`

Open `FrontendWebsiteUrl` in your browser.

### 9. Verify a stored DynamoDB item

After pressing the hosted button, verify that a click was stored:

```bash
aws dynamodb scan \
  --table-name button-clicker-table \
  --region eu-central-1 \
  --max-items 5
```

### 10. Clean up

Delete the stack when you are done testing:

```bash
sam delete --region eu-central-1
```

This project creates real AWS resources, so cleanup matters.

## Helper Scripts

- `./scripts/write_frontend_config.sh`
  Reads `ClickApiUrl` from CloudFormation outputs and writes `frontend/config.js`.
- `./scripts/deploy_frontend_to_s3.sh`
  Reads `FrontendBucketName` from CloudFormation outputs and uploads the frontend files.

Both scripts use your existing AWS CLI configuration, including `AWS_PROFILE` and `AWS_DEFAULT_REGION` if set.

## Testing

Local tests do not require real AWS calls or valid AWS credentials for pytest.

```bash
.venv/bin/pytest -q
```

If SAM CLI is installed:

```bash
sam validate
```

## Known Limitations / Not Production-Grade

- The API is public and unauthenticated.
- CORS is intentionally broad for demo purposes.
- The frontend is hosted on an S3 static website endpoint for learning, not a hardened production setup.
- There is no CloudFront distribution, custom domain, or production-grade HTTPS frontend architecture.
- There is no auth, user management, rate limiting, abuse protection, or WAF.
- DynamoDB access patterns are minimal and designed for a demo, not a full product.


## Security Notes

- Never commit AWS credentials, access keys, or secrets.
- Never commit `.env` files with sensitive values.
- Do not commit `frontend/config.js`.
- AWS credentials should be managed through secure local configuration or IAM roles.
