def test_create_list_and_patch_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"
    assert "created_at" in data and "updated_at" in data

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.get("/notes/", params={"q": "Hello", "limit": 10, "sort": "-created_at"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    note_id = data["id"]
    r = client.patch(f"/notes/{note_id}", json={"title": "Updated"})
    assert r.status_code == 200
    patched = r.json()
    assert patched["title"] == "Updated"


def test_note_tag_relationship(client):
    r = client.post("/notes/", json={"title": "Tagged", "content": "Body"})
    note_id = r.json()["id"]
    assert r.json()["tags"] == []

    r = client.post(f"/notes/{note_id}/tags", json={"name": "Work"})
    assert r.status_code == 201, r.text
    tags = r.json()["tags"]
    assert [t["name"] for t in tags] == ["work"]

    r = client.post(f"/notes/{note_id}/tags", json={"name": "work"})
    assert r.status_code == 201
    assert len(r.json()["tags"]) == 1

    r = client.post(f"/notes/{note_id}/tags", json={"name": "urgent"})
    assert r.status_code == 201
    assert sorted(t["name"] for t in r.json()["tags"]) == ["urgent", "work"]

    r = client.get("/notes/tags")
    assert r.status_code == 200
    assert sorted(t["name"] for t in r.json()) == ["urgent", "work"]

    r = client.get("/notes/", params={"tag": "urgent"})
    assert r.status_code == 200
    assert [n["id"] for n in r.json()] == [note_id]

    r = client.delete(f"/notes/{note_id}/tags/urgent")
    assert r.status_code == 200
    assert [t["name"] for t in r.json()["tags"]] == ["work"]

    r = client.delete(f"/notes/{note_id}/tags/does-not-exist")
    assert r.status_code == 404


def test_add_tag_to_missing_note_returns_404(client):
    r = client.post("/notes/999999/tags", json={"name": "x"})
    assert r.status_code == 404
