import json
import os
import uuid
from datetime import datetime, timezone

import boto3


def json_response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
        },
        "body": json.dumps(payload),
    }


def parse_body(event):
    body = event.get("body")
    if body is None:
        raise ValueError("request body is required")

    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("request body must be valid JSON") from exc

    if not isinstance(payload, dict):
        raise ValueError("request body must be a JSON object")

    return payload


def validate_click_payload(payload):
    button_id = payload.get("button_id")
    if not isinstance(button_id, str):
        raise ValueError("button_id is required and must be a non-empty string")

    button_id = button_id.strip()
    if not button_id:
        raise ValueError("button_id is required and must be a non-empty string")

    timestamp = payload.get("timestamp")
    if timestamp is not None and not isinstance(timestamp, str):
        raise ValueError("timestamp must be a string when provided")

    return {
        "button_id": button_id,
        "timestamp": timestamp,
    }


def build_click_event(payload, event):
    headers = event.get("headers") or {}
    user_agent = headers.get("user-agent") or headers.get("User-Agent")
    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    created_at = created_at.replace("+00:00", "Z")

    return {
        "click_id": str(uuid.uuid4()),
        "button_id": payload["button_id"],
        "timestamp": payload.get("timestamp"),
        "created_at": created_at,
        "user_agent": user_agent,
    }


def write_click_event(click_event, dynamodb_resource=None):
    table_name = os.environ.get("TABLE_NAME")
    if not table_name:
        raise RuntimeError("TABLE_NAME environment variable is not set")

    dynamodb = dynamodb_resource or boto3.resource("dynamodb")
    table = dynamodb.Table(table_name)
    return table.put_item(Item=click_event)


def lambda_handler(event, context):
    """Validate a click request and store the click event in DynamoDB."""
    try:
        payload = parse_body(event)
        validated_payload = validate_click_payload(payload)
    except ValueError as exc:
        return json_response(400, {"error": str(exc)})

    click_event = build_click_event(validated_payload, event)

    try:
        write_click_event(click_event)
    except RuntimeError as exc:
        return json_response(500, {"error": str(exc)})
    except Exception as exc:
        print(f"failed to store click event: {exc}")
        return json_response(500, {"error": "failed to store click event"})

    return json_response(
        200,
        {
            "message": "click event stored",
            "click_event": click_event,
        },
    )
