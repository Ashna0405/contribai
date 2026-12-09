from unittest.mock import MagicMock, patch

from github import github_client


def fake_response(status, payload=None):
    response = MagicMock()
    response.status_code = status
    response.json.return_value = payload or {}
    return response


def test_get_issue_success():
    payload = {
        "number": 42,
        "title": "Fix typo",
        "body": None,
        "labels": [{"name": "documentation"}],
        "state": "open",
        "user": {"login": "someone"},
        "comments": 2,
        "html_url": "https://github.com/o/r/issues/42",
    }
    with patch.object(github_client.requests, "get", return_value=fake_response(200, payload)):
        issue = github_client.get_issue("o", "r", 42)
    assert issue["id"] == 42
    assert issue["labels"] == ["documentation"]
    assert issue["body"] == "No description provided."
    assert issue["repo"] == "o/r"


def test_get_issue_not_found_returns_error():
    with patch.object(github_client.requests, "get", return_value=fake_response(404)):
        issue = github_client.get_issue("o", "r", 999)
    assert "does not exist" in issue["error"]


def test_get_issue_bad_token_returns_error():
    with patch.object(github_client.requests, "get", return_value=fake_response(401)):
        issue = github_client.get_issue("o", "r", 1)
    assert "GITHUB_TOKEN" in issue["error"]


def test_get_repo_contents_returns_empty_list_on_failure():
    with patch.object(github_client.requests, "get", return_value=fake_response(500)):
        assert github_client.get_repo_contents("o", "r") == []
