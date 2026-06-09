# button-clicker-aws

A small serverless AWS learning project. The long-term goal is to track button click events from a static frontend and store them in DynamoDB through a simple AWS backend.

## Intended Architecture

`Frontend -> API Gateway -> Lambda -> DynamoDB`

- `frontend/` will contain a static page with a button users can click.
- API Gateway will expose a `POST /click` endpoint.
- Lambda will receive the click event and handle the backend logic.
- DynamoDB will store click records later in the project.

## Current Status

The project is now ready for a first backend-only deployment smoke test.

- The Lambda validates incoming JSON requests.
- Valid click events are written to DynamoDB.
- Local pytest coverage exists for validation and the DynamoDB write path.
- The SAM template defines the Lambda, HTTP API route, DynamoDB table, and write permission.
- Frontend API integration is still intentionally not implemented.

## Local Setup

Create and activate a virtual environment, then install development dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Project Layout

```text
button-clicker-aws/
├── README.md
├── template.yaml
├── src/
│   └── app.py
├── frontend/
│   └── index.html
├── tests/
│   └── test_app.py
├── docs/
│   ├── architecture.md
│   └── screenshots/
├── Makefile
├── requirements.txt
├── requirements-dev.txt
└── .gitignore
```

## Local Test

```bash
make test
```

## Phase 4: Backend deployment smoke test

This phase deploys the first real backend path:

`API Gateway -> Lambda -> DynamoDB`

The first deploy creates real AWS resources and may incur small costs. Keep your AWS budget alert active while testing.

### 1. Validate and build

```bash
sam validate --region eu-central-1
sam build
```

### 2. Deploy the backend

Do not commit credentials. Use your normal AWS CLI or IAM role setup.

```bash
sam deploy --guided --region eu-central-1
```

During the guided deploy, choose simple defaults where possible and allow SAM to save the configuration for later reuse.

### 3. Get the API URL

After deployment, find the API URL in the stack outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name button-clicker-aws \
  --region eu-central-1 \
  --query "Stacks[0].Outputs"
```

The template output is named `ClickApiUrl`. It should already include the `/click` path.

You can store it in a shell variable:

```bash
API_URL="https://your-api-id.execute-api.eu-central-1.amazonaws.com/click"
```

### 4. Smoke test the API with curl

This test does not require CORS because it is a direct command-line request. Browser frontend integration will need CORS later.

```bash
curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -H "User-Agent: button-clicker-smoke-test" \
  -d '{"button_id":"main-button","timestamp":"2026-06-09T12:00:00Z"}'
```

Expected result:
- HTTP status `200`
- JSON response with `message: "click event stored"`
- A `click_event` object containing `click_id`, `button_id`, `created_at`, and `user_agent`

### 5. Check DynamoDB for a stored item

Use the deployed table name from the stack outputs or from the Lambda environment variable. Then scan the table:

```bash
aws dynamodb scan \
  --table-name button-clicker-table \
  --region eu-central-1 \
  --max-items 5
```

This should show at least one stored click item after a successful `curl` request.

### 6. Check CloudWatch logs

If the API call fails, inspect the Lambda logs:

```bash
sam logs -n ClickFunction --stack-name button-clicker-aws --region eu-central-1 --tail
```

You can also use the CloudWatch Logs console if preferred.

### 7. Clean up

Delete the stack when you are done testing:

```bash
sam delete --region eu-central-1
```

## Security Notes

- Never commit AWS credentials, access keys, or secrets.
- Never commit `.env` files with sensitive values.
- AWS credentials should be managed through secure local configuration or IAM roles.
