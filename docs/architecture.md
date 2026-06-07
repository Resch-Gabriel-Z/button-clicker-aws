# Architecture

This project is intentionally small and beginner-friendly.

The final flow is expected to work like this:

1. A user clicks a button in the static frontend.
2. The frontend sends a `POST /click` request to API Gateway.
3. API Gateway invokes a Python Lambda function.
4. Lambda validates the request and stores a click event in DynamoDB.

In Phase 1, this architecture is documented only as a skeleton. The backend logic and deployment steps will be added later.

## Mermaid Diagram

```mermaid
flowchart LR
    A[Frontend Button] --> B[API Gateway<br/>POST /click]
    B --> C[Lambda Function<br/>Python]
    C --> D[DynamoDB Table]
```
