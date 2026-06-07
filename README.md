# button-clicker-aws

A small serverless AWS learning project. The long-term goal is to track button click events from a static frontend and store them in DynamoDB through a simple AWS backend.

## Intended Architecture

`Frontend -> API Gateway -> Lambda -> DynamoDB`

- `frontend/` will contain a static page with a button users can click.
- API Gateway will expose a `POST /click` endpoint.
- Lambda will receive the click event and handle the backend logic.
- DynamoDB will store click records later in the project.

## Phase 1 Status

Phase 1 creates only the project skeleton.

- Project folders and starter files are in place.
- A minimal Lambda handler exists in `src/app.py`.
- A simple local pytest test exists in `tests/test_app.py`.
- A basic frontend placeholder exists in `frontend/index.html`.
- A beginner-friendly AWS SAM template skeleton exists in `template.yaml`.
- No real DynamoDB writes are implemented yet.
- Nothing has been deployed yet.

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

## Deploy Placeholder

Deployment instructions will be added in a later phase after the backend is implemented.

Expected future commands:

```bash
make build
make deploy
```

## Test Placeholder

For now, local tests can be run with:

```bash
make test
```

Additional integration and deployment validation steps will be added later.

## Teardown Placeholder

Teardown instructions will be added in a later phase.

Expected future command:

```bash
make delete
```

## Security Notes

- Never commit AWS credentials, access keys, or secrets.
- Never commit `.env` files with sensitive values.
- AWS credentials should be managed through secure local configuration or IAM roles.
