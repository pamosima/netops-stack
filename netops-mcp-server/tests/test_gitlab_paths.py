"""GitLab paths must not reach other API endpoints or files outside the allowlist."""

import httpx
import pytest

from netops_mcp_server import gitlab_tools


@pytest.fixture
def requested(monkeypatch):
    """Collect the raw path and query of every request instead of sending it."""
    urls = []

    def answer(request):
        urls.append(request.url.raw_path.decode())
        return httpx.Response(200, json={"content": ""})

    client = httpx.Client
    monkeypatch.setattr(gitlab_tools, "GITLAB_URL", "https://gitlab.invalid")
    monkeypatch.setattr(
        gitlab_tools.httpx, "Client", lambda **kw: client(transport=httpx.MockTransport(answer), **kw)
    )
    return urls


def test_normal_artifact_path_works(requested):
    result = gitlab_tools.get_gitlab_job_artifact("1", 5, "ansible/configs/baseline/sw-1.diff")
    assert result["success"]
    assert requested == ["/api/v4/projects/1/jobs/5/artifacts/ansible/configs/baseline/sw-1.diff"]


@pytest.mark.parametrize("path", [
    "../../../../user",
    "ansible/../../trace",
    "%2e%2e/trace",
    "..%2ftrace",
    "a?job=x",
    "a#b",
    "a\\..\\b",
    "a\nb",
    "/a",
    "a//b",
    "./a",
])
def test_bad_artifact_paths_are_refused_without_a_request(requested, path):
    assert gitlab_tools.get_gitlab_job_artifact("1", 5, path)["success"] is False
    assert requested == []


@pytest.mark.parametrize("project", ["group/repo", "group%2Frepo"])
def test_normal_file_path_works(requested, project):
    assert gitlab_tools.get_gitlab_repository_file(project, "ansible/site.yml")["success"]
    assert requested == ["/api/v4/projects/group%2Frepo/repository/files/ansible%2Fsite%2Eyml?ref=main"]


@pytest.mark.parametrize("path, sent", [
    ("ansible/%2e%2e/README.md", "ansible%2F%252e%252e%2FREADME%2Emd"),
    ("ansible/x?ref=other", "ansible%2Fx%3Fref%3Dother"),
    ("ansible/x#y", "ansible%2Fx%23y"),
])
def test_special_characters_stay_part_of_the_file_name(requested, path, sent):
    gitlab_tools.get_gitlab_repository_file("1", path)
    assert requested == [f"/api/v4/projects/1/repository/files/{sent}?ref=main"]
