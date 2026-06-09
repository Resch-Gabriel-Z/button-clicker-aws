# button-clicker-aws

A small serverless AWS learning project. The long-term goal is to track button click events from a static frontend and store them in DynamoDB through a simple AWS backend.

## Intended Architecture

`Frontend -> API Gateway -> Lambda -> DynamoDB`

- `frontend/` will contain a static page with a button users can click.
- API Gateway will expose a `POST /click` endpoint.
- Lambda will receive the click event and handle the backend logic.
- DynamoDB will store click records later in the project.

## Current Status

The project now supports the full learning flow from browser click to stored DynamoDB item.

- The Lambda validates incoming JSON requests.
- Valid click events are written to DynamoDB.
- Local pytest coverage exists for validation and the DynamoDB write path.
- The SAM template defines the Lambda, HTTP API route, DynamoDB table, and write permission.
- The static frontend can call the deployed backend with `fetch`.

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

## Phase 5: Frontend button to API

This phase connects the static browser button to the deployed backend with `fetch`.

Browser requests need CORS. Earlier `curl` tests worked without CORS because they were not running in a browser.

### 1. Paste the deployed API URL into the frontend

Phase 6 moves the frontend API URL into `frontend/config.js` so `frontend/index.html` does not need deployment-specific edits anymore.

Use the Phase 6 config steps below before testing the browser button.

### 2. If you changed the SAM template for CORS

This repo now includes a minimal demo CORS configuration for the HTTP API. If your deployed stack was created before this change, validate, build, and redeploy it:

```bash
sam validate
sam build
sam deploy
```

### 3. Open the frontend locally

You can open the file directly in your browser or serve it locally with Python:

```bash
python3 -m http.server 8000
```

Then open:

```text
http://localhost:8000/frontend/
```

### 4. Test a click from the browser

- Open the page
- Click the button
- Wait for the status text to update
- Confirm that a returned `click_id` is shown on the page

If the request fails, open the browser developer tools and check the network request and console output.

### 5. Check DynamoDB after a browser click

```bash
aws dynamodb scan \
  --table-name button-clicker-table \
  --region eu-central-1 \
  --max-items 5
```

You should see a new item after a successful browser request.

## Phase 6: Frontend config cleanup

This phase separates deployment-specific frontend configuration from the main application code.

`frontend/config.js` is local deployment config. It should not contain secrets, but it should still stay out of git because it contains environment-specific values for your deployed stack.

### 1. Create the local frontend config

Copy the example file:

```bash
cp frontend/config.example.js frontend/config.js
```

Then edit `frontend/config.js` and paste your deployed `ClickApiUrl`:

```js
window.APP_CONFIG = {
  API_URL: "https://your-api-id.execute-api.eu-central-1.amazonaws.com/click",
};
```

### 2. Or generate it from the deployed stack

If your AWS CLI is already configured, you can generate `frontend/config.js` automatically:

```bash
bash scripts/write_frontend_config.sh
```

This script reads the `ClickApiUrl` CloudFormation output from the `button-clicker-aws` stack and writes `frontend/config.js`.

If you want to use a different stack name, pass it as the first argument:

```bash
bash scripts/write_frontend_config.sh your-stack-name
```

The script uses your current AWS CLI configuration, including `AWS_PROFILE` and `AWS_DEFAULT_REGION` if you have them set.

### 3. Why separate config from application code

- `frontend/index.html` stays reusable across deployments.
- Deployment-specific values are easier to replace without editing app logic.
- Git history stays cleaner because local config changes are not mixed with frontend behavior changes.

### 4. Open and test the frontend

```bash
python3 -m http.server 8000
```

Then open:

```text
http://localhost:8000/frontend/
```

If `frontend/config.js` is missing or still contains the placeholder value, the page will show a clear status message and will not send the request.

## Phase 7: Visual polish and S3 website hosting

This phase keeps the frontend plain HTML, CSS, and JavaScript, but makes it feel more like a real small website.

- The local page now uses a matte pastel card layout with a clearer status area.
- The SAM template can now create an S3 static website bucket for the frontend.
- The S3 website endpoint makes the demo frontend publicly reachable online.

This is still demo hosting, not a production-grade frontend setup. A more professional version would later add CloudFront and possibly a custom domain, but those are intentionally out of scope here.

### 1. Run local checks

```bash
.venv/bin/pytest -q
sam validate
sam build
```

### 2. Deploy the updated stack

If you added the S3 website resources to your stack for the first time, deploy the updated SAM template:

```bash
sam deploy
```

### 3. Prepare frontend config

Generate the local frontend config from CloudFormation outputs:

```bash
./scripts/write_frontend_config.sh
```

Or create it manually from the template:

```bash
cp frontend/config.example.js frontend/config.js
```

Then paste your deployed `ClickApiUrl` if needed.

### 4. Upload the frontend to S3

```bash
./scripts/deploy_frontend_to_s3.sh
```

This uploads:

- `frontend/index.html`
- `frontend/config.js`

### 5. Find the website URL

Get the stack outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name button-clicker-aws \
  --query "Stacks[0].Outputs"
```

Look for:

- `FrontendBucketName`
- `FrontendWebsiteUrl`
- `ClickApiUrl`

Open `FrontendWebsiteUrl` in your browser to use the hosted button.

### 6. Verify a hosted click reached DynamoDB

After pressing the hosted button, scan the table:

```bash
aws dynamodb scan \
  --table-name button-clicker-table \
  --region eu-central-1 \
  --max-items 5
```

You should see a new click item appear after a successful hosted request.

## Security Notes

- Never commit AWS credentials, access keys, or secrets.
- Never commit `.env` files with sensitive values.
- `frontend/config.js` should not contain secrets, but it is still local deployment config and should not be committed.
- AWS credentials should be managed through secure local configuration or IAM roles.
