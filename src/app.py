import json
import uuid
from datetime import datetime, timezone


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
    except json.JSONDecodeError as exc:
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


def lambda_handler(event, context):
    """Validate a click request and build a local click event."""
    try:
        payload = parse_body(event)
        validated_payload = validate_click_payload(payload)
    except ValueError as exc:
        return json_response(400, {"error": str(exc)})

    click_event = build_click_event(validated_payload, event)

    return json_response(
        200,
        {
            "message": "click event accepted",
            "click_event": click_event,
        },
    )
