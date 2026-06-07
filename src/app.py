import json


def lambda_handler(event, context):
    """Minimal Lambda handler placeholder for Phase 1."""
    body = {
        "message": "button-clicker-aws project skeleton is ready",
        "phase": 1,
        "status": "ok",
    }

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
        },
        "body": json.dumps(body),
    }
