from backend.app.services.extract import (
    extract_action_items,
    extract_action_items_detailed,
    extract_hashtags,
)


def test_extract_action_items():
    text = """
    This is a note
    - TODO: write tests
    - ACTION: review PR
    - Ship it!
    Not actionable
    """.strip()
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "ACTION: review PR" in items
    assert "Ship it!" in items


def test_extract_action_items_recognizes_more_prefixes_and_urgency():
    text = """
    - FIXME: broken build
    - Follow-up: send recap
    - This is urgent, call the client
    Nothing to see here
    """.strip()
    items = extract_action_items(text)
    assert "FIXME: broken build" in items
    assert "Follow-up: send recap" in items
    assert any("urgent" in item.lower() for item in items)
    assert "Nothing to see here" not in items


def test_extract_action_items_handles_checkboxes():
    text = """
    - [ ] Buy milk
    - [x] Already done
    - [ ] Call the vet
    """.strip()
    items = extract_action_items(text)
    assert "Buy milk" in items
    assert "Call the vet" in items
    assert "Already done" not in items
    assert not any("[x]" in item.lower() for item in items)


def test_extract_hashtags():
    text = "Plan the launch #Marketing and tell #eng about #Marketing again"
    tags = extract_hashtags(text)
    assert tags == ["marketing", "eng"]


def test_extract_action_items_detailed_reports_priority_due_and_tags():
    text = """
    - [ ] Ship the release by friday #eng
    - [x] Reviewed the doc
    - TODO: this is urgent, page oncall
    """.strip()
    detailed = extract_action_items_detailed(text)

    ship = next(item for item in detailed if "Ship the release" in item["text"])
    assert ship["completed"] is False
    assert ship["due"] == "friday"
    assert ship["tags"] == ["eng"]

    reviewed = next(item for item in detailed if "Reviewed the doc" in item["text"])
    assert reviewed["completed"] is True

    urgent = next(item for item in detailed if "page oncall" in item["text"])
    assert urgent["priority"] == "high"
