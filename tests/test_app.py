import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import app
from src.app import lambda_handler, write_click_event


def make_event(body=None, headers=None):
    event = {}
    if body is not None:
        event["body"] = json.dumps(body) if not isinstance(body, str) else body
    if headers is not None:
        event["headers"] = headers
    return event


def parse_response_body(response):
    return json.loads(response["body"])


class FakeTable:
    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.items = []

    def put_item(self, Item):
        if self.should_fail:
            raise Exception("simulated dynamodb failure")

        self.items.append(Item)
        return {"ResponseMetadata": {"HTTPStatusCode": 200}}


class FakeDynamoDBResource:
    def __init__(self, table):
        self.table = table
        self.requested_table_name = None

    def Table(self, table_name):
        self.requested_table_name = table_name
        return self.table


def test_valid_request_returns_status_code_200(monkeypatch):
    recorded = {}

    def fake_write_click_event(click_event, dynamodb_resource=None):
        recorded["click_event"] = click_event

    monkeypatch.setattr(app, "write_click_event", fake_write_click_event)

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
    assert recorded["click_event"]["button_id"] == "main-button"


def test_valid_request_calls_dynamodb_write_path(monkeypatch):
    recorded = {}

    def fake_write_click_event(click_event, dynamodb_resource=None):
        recorded["click_event"] = click_event

    monkeypatch.setattr(app, "write_click_event", fake_write_click_event)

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
    assert recorded["click_event"]["button_id"] == "main-button"
    assert recorded["click_event"]["timestamp"] == "2026-06-07T12:00:00Z"


def test_valid_request_response_contains_expected_fields(monkeypatch):
    monkeypatch.setattr(app, "write_click_event", lambda click_event, dynamodb_resource=None: None)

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

    assert body["message"] == "click event stored"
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


def test_user_agent_header_is_copied_into_click_event(monkeypatch):
    monkeypatch.setattr(app, "write_click_event", lambda click_event, dynamodb_resource=None: None)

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


def test_missing_table_name_returns_500(monkeypatch):
    monkeypatch.delenv("TABLE_NAME", raising=False)

    response = lambda_handler(make_event({"button_id": "main-button"}), None)

    assert response["statusCode"] == 500
    assert (
        parse_response_body(response)["error"]
        == "TABLE_NAME environment variable is not set"
    )


def test_dynamodb_write_exception_returns_500(monkeypatch):
    monkeypatch.setenv("TABLE_NAME", "button-clicker-table")

    def fake_write_click_event(click_event, dynamodb_resource=None):
        raise Exception("simulated dynamodb failure")

    monkeypatch.setattr(app, "write_click_event", fake_write_click_event)

    response = lambda_handler(make_event({"button_id": "main-button"}), None)

    assert response["statusCode"] == 500
    assert parse_response_body(response)["error"] == "failed to store click event"


def test_write_click_event_uses_fake_dynamodb_resource(monkeypatch):
    monkeypatch.setenv("TABLE_NAME", "button-clicker-table")
    fake_table = FakeTable()
    fake_resource = FakeDynamoDBResource(fake_table)
    click_event = {
        "click_id": "1234",
        "button_id": "main-button",
        "timestamp": "2026-06-07T12:00:00Z",
        "created_at": "2026-06-08T12:00:00Z",
        "user_agent": "pytest-agent/1.0",
    }

    response = write_click_event(click_event, dynamodb_resource=fake_resource)

    assert fake_resource.requested_table_name == "button-clicker-table"
    assert fake_table.items == [click_event]
    assert response["ResponseMetadata"]["HTTPStatusCode"] == 200
