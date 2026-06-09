# Deployment Smoke Test

This document covers the first real backend deployment for `button-clicker-aws`.

The goal is to verify this flow:

`API Gateway -> Lambda -> DynamoDB`

## Before You Start

- Keep your AWS budget alert active.
- Make sure your AWS CLI credentials are configured locally.
- Do not commit credentials, access keys, or secrets.
- The first deployment creates real AWS resources.

## Validate and Build

```bash
sam validate --region eu-central-1
sam build
```

## Deploy

```bash
sam deploy --guided --region eu-central-1
```

Use simple defaults during the guided deploy. Let SAM save the configuration if you want easier redeploys later.

## Find the API URL

After deploy, check the CloudFormation outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name button-clicker-aws \
  --region eu-central-1 \
  --query "Stacks[0].Outputs"
```

Look for `ClickApiUrl`.

## Smoke Test with curl

Direct `curl` requests do not require CORS. CORS will matter later when the browser frontend calls the API.

```bash
API_URL="https://your-api-id.execute-api.eu-central-1.amazonaws.com/click"

curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -H "User-Agent: button-clicker-smoke-test" \
  -d '{"button_id":"main-button","timestamp":"2026-06-09T12:00:00Z"}'
```

Expected result:

- HTTP 200
- JSON body with `message: "click event stored"`
- Returned `click_event` data including `click_id`

## Browser Frontend Note

The static frontend now uses `fetch`, which does require CORS in the browser.

If you updated the template to include CORS after your first deployment, run:

```bash
sam validate
sam build
sam deploy
```

Then paste the deployed `ClickApiUrl` into `frontend/index.html` before testing from the browser.

## Check DynamoDB

```bash
aws dynamodb scan \
  --table-name button-clicker-table \
  --region eu-central-1 \
  --max-items 5
```

## Check Lambda Logs

```bash
sam logs -n ClickFunction --stack-name button-clicker-aws --region eu-central-1 --tail
```

## Clean Up

```bash
sam delete --region eu-central-1
```
