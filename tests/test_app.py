import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.app import lambda_handler


def make_event(body=None, headers=None):
    event = {}
    if body is not None:
        event["body"] = json.dumps(body) if not isinstance(body, str) else body
    if headers is not None:
        event["headers"] = headers
    return event


def parse_response_body(response):
    return json.loads(response["body"])


def test_valid_request_returns_status_code_200():
    response = lambda_handler(
        make_event(
            {
                "button_id": "main-button",
                "timestamp": "2026-06-07T12:00:00Z",
            }
        ),
        None,
    )

    assert response["statusCode"] == 200
    assert response["headers"]["Content-Type"] == "application/json"


def test_valid_request_response_contains_expected_fields():
    response = lambda_handler(
        make_event(
            {
                "button_id": "main-button",
                "timestamp": "2026-06-07T12:00:00Z",
            }
        ),
        None,
    )

    body = parse_response_body(response)
    click_event = body["click_event"]

    assert body["message"] == "click event accepted"
    assert "click_event" in body
    assert click_event["button_id"] == "main-button"
    assert click_event["timestamp"] == "2026-06-07T12:00:00Z"
    assert click_event["user_agent"] is None
    assert "created_at" in click_event
    assert "click_id" in click_event
    uuid.UUID(click_event["click_id"])


def test_missing_body_returns_400():
    response = lambda_handler({}, None)

    assert response["statusCode"] == 400
    assert parse_response_body(response)["error"] == "request body is required"


def test_invalid_json_returns_400():
    response = lambda_handler(make_event(body="{not valid json}"), None)

    assert response["statusCode"] == 400
    assert parse_response_body(response)["error"] == "request body must be valid JSON"


def test_missing_button_id_returns_400():
    response = lambda_handler(make_event({"timestamp": "2026-06-07T12:00:00Z"}), None)

    assert response["statusCode"] == 400
    assert (
        parse_response_body(response)["error"]
        == "button_id is required and must be a non-empty string"
    )


def test_empty_button_id_returns_400():
    response = lambda_handler(make_event({"button_id": ""}), None)

    assert response["statusCode"] == 400
    assert (
        parse_response_body(response)["error"]
        == "button_id is required and must be a non-empty string"
    )


def test_whitespace_only_button_id_returns_400():
    response = lambda_handler(make_event({"button_id": "   "}), None)

    assert response["statusCode"] == 400
    assert (
        parse_response_body(response)["error"]
        == "button_id is required and must be a non-empty string"
    )


def test_non_string_button_id_returns_400():
    response = lambda_handler(make_event({"button_id": 123}), None)

    assert response["statusCode"] == 400
    assert (
        parse_response_body(response)["error"]
        == "button_id is required and must be a non-empty string"
    )


def test_non_string_timestamp_returns_400():
    response = lambda_handler(
        make_event(
            {
                "button_id": "main-button",
                "timestamp": 12345,
            }
        ),
        None,
    )

    assert response["statusCode"] == 400
    assert parse_response_body(response)["error"] == "timestamp must be a string when provided"


def test_user_agent_header_is_copied_into_click_event():
    response = lambda_handler(
        make_event(
            {"button_id": "main-button"},
            headers={"User-Agent": "pytest-agent/1.0"},
        ),
        None,
    )

    body = parse_response_body(response)

    assert response["statusCode"] == 200
    assert body["click_event"]["user_agent"] == "pytest-agent/1.0"
