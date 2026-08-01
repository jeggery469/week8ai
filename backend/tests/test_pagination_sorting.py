import time


def _create_notes(client, titles):
    ids = []
    for title in titles:
        r = client.post("/notes/", json={"title": title, "content": f"body for {title}"})
        assert r.status_code == 201, r.text
        ids.append(r.json()["id"])
        time.sleep(0.01)  # ensure distinct created_at values for ordering assertions
    return ids


def _create_action_items(client, descriptions):
    ids = []
    for description in descriptions:
        r = client.post("/action-items/", json={"description": description})
        assert r.status_code == 201, r.text
        ids.append(r.json()["id"])
        time.sleep(0.01)
    return ids


def test_notes_default_sort_is_newest_first_by_id(client):
    ids = _create_notes(client, ["Alpha", "Beta", "Gamma"])

    r = client.get("/notes/")
    assert r.status_code == 200
    returned_ids = [n["id"] for n in r.json() if n["id"] in ids]
    assert returned_ids == list(reversed(ids))


def test_notes_sort_ascending_by_explicit_field(client):
    ids = _create_notes(client, ["Alpha", "Beta", "Gamma"])

    r = client.get("/notes/", params={"sort": "id"})
    assert r.status_code == 200
    returned_ids = [n["id"] for n in r.json() if n["id"] in ids]
    assert returned_ids == ids


def test_notes_sort_by_title(client):
    _create_notes(client, ["Zebra", "Apple", "Mango"])

    r = client.get("/notes/", params={"sort": "title", "q": ""})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json() if n["title"] in {"Zebra", "Apple", "Mango"}]
    assert titles == ["Apple", "Mango", "Zebra"]

    r = client.get("/notes/", params={"sort": "-title"})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json() if n["title"] in {"Zebra", "Apple", "Mango"}]
    assert titles == ["Zebra", "Mango", "Apple"]


def test_notes_pagination_skip_and_limit(client):
    ids = _create_notes(client, ["One", "Two", "Three", "Four"])

    r = client.get("/notes/", params={"sort": "id", "skip": 1, "limit": 2})
    assert r.status_code == 200
    returned_ids = [n["id"] for n in r.json()]
    assert returned_ids == ids[1:3]


def test_notes_pagination_skip_beyond_total_returns_empty(client):
    _create_notes(client, ["Solo"])

    r = client.get("/notes/", params={"skip": 10_000, "limit": 10})
    assert r.status_code == 200
    assert r.json() == []


def test_notes_limit_over_max_is_rejected(client):
    r = client.get("/notes/", params={"limit": 201})
    assert r.status_code == 422

    r = client.get("/notes/", params={"limit": 200})
    assert r.status_code == 200


def test_notes_unknown_sort_field_falls_back_to_default(client):
    ids = _create_notes(client, ["First", "Second"])

    r = client.get("/notes/", params={"sort": "not_a_real_field"})
    assert r.status_code == 200
    returned_ids = [n["id"] for n in r.json() if n["id"] in ids]
    assert returned_ids == list(reversed(ids))


def test_action_items_pagination_and_completed_filter(client):
    ids = _create_action_items(client, ["one", "two", "three", "four"])
    for item_id in ids[:2]:
        r = client.put(f"/action-items/{item_id}/complete")
        assert r.status_code == 200

    r = client.get("/action-items/", params={"completed": True, "sort": "id"})
    assert r.status_code == 200
    returned_ids = [i["id"] for i in r.json() if i["id"] in ids]
    assert returned_ids == ids[:2]

    r = client.get("/action-items/", params={"completed": False, "sort": "id"})
    assert r.status_code == 200
    returned_ids = [i["id"] for i in r.json() if i["id"] in ids]
    assert returned_ids == ids[2:]


def test_action_items_pagination_skip_and_limit(client):
    ids = _create_action_items(client, ["a", "b", "c", "d", "e"])

    r = client.get("/action-items/", params={"sort": "id", "skip": 2, "limit": 2})
    assert r.status_code == 200
    returned_ids = [i["id"] for i in r.json()]
    assert returned_ids == ids[2:4]


def test_action_items_sort_descending_by_id(client):
    ids = _create_action_items(client, ["x", "y", "z"])

    r = client.get("/action-items/", params={"sort": "-id"})
    assert r.status_code == 200
    returned_ids = [i["id"] for i in r.json() if i["id"] in ids]
    assert returned_ids == list(reversed(ids))


def test_action_items_limit_over_max_is_rejected(client):
    r = client.get("/action-items/", params={"limit": 500})
    assert r.status_code == 422
