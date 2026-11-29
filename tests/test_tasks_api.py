"""Meaningful API tests for the Task API contract (docs/API_SPEC.md)."""
import pytest


def create_task(client, title="Read CI logs"):
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 201
    return response.json()


def test_create_task_returns_201_with_todo_status(client):
    response = client.post("/tasks", json={"title": "Read CI logs"})

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Read CI logs"
    assert body["status"] == "todo"
    assert isinstance(body["id"], int)

    listed = client.get("/tasks").json()
    assert listed == [body]


@pytest.mark.parametrize("title", ["", "x" * 121])
def test_create_task_with_invalid_title_returns_422(client, title):
    response = client.post("/tasks", json={"title": title})

    assert response.status_code == 422
    assert client.get("/tasks").json() == []


def test_create_task_with_max_length_title_succeeds(client):
    response = client.post("/tasks", json={"title": "x" * 120})

    assert response.status_code == 201


def test_patch_task_status_to_done_returns_200(client):
    task = create_task(client)

    response = client.patch(f"/tasks/{task['id']}", json={"status": "done"})

    assert response.status_code == 200
    assert response.json() == {"id": task["id"], "title": task["title"], "status": "done"}
    assert client.get("/tasks").json()[0]["status"] == "done"


def test_patch_task_with_invalid_status_returns_422(client):
    task = create_task(client)

    response = client.patch(f"/tasks/{task['id']}", json={"status": "finished"})

    assert response.status_code == 422
    assert client.get("/tasks").json()[0]["status"] == "todo"


def test_patch_unknown_task_returns_404(client):
    response = client.patch("/tasks/9999", json={"status": "done"})

    assert response.status_code == 404


def test_delete_unknown_task_returns_404(client):
    response = client.delete("/tasks/9999")

    assert response.status_code == 404


def test_delete_existing_task_returns_204_and_removes_it(client):
    task = create_task(client)

    response = client.delete(f"/tasks/{task['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/tasks").json() == []
