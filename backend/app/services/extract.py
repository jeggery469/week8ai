import re
from typing import TypedDict

ACTION_PREFIXES = ("todo:", "action:", "fixme:", "follow-up:", "followup:", "next:")
URGENCY_KEYWORDS = ("urgent", "asap", "important", "critical")
CHECKBOX_PATTERN = re.compile(r"^\[( |x|X)\]\s*(.+)$")
HASHTAG_PATTERN = re.compile(r"#(\w+)")
DUE_DATE_PATTERN = re.compile(
    r"\b(?:due|by)\s*:?\s*(\d{4}-\d{2}-\d{2}|monday|tuesday|wednesday|thursday|friday|saturday|sunday|today|tomorrow)\b",
    re.IGNORECASE,
)


class ActionItemMatch(TypedDict):
    text: str
    completed: bool
    priority: str
    tags: list[str]
    due: str | None


def _clean_lines(text: str) -> list[str]:
    return [line.strip("- ") for line in text.splitlines() if line.strip()]


def extract_hashtags(text: str) -> list[str]:
    seen: dict[str, None] = {}
    for match in HASHTAG_PATTERN.finditer(text):
        seen.setdefault(match.group(1).lower(), None)
    return list(seen)


def extract_action_items(text: str) -> list[str]:
    results: list[str] = []
    for line in _clean_lines(text):
        normalized = line.lower()
        checkbox_match = CHECKBOX_PATTERN.match(line)
        if checkbox_match:
            is_checked = checkbox_match.group(1).lower() == "x"
            if not is_checked:
                results.append(checkbox_match.group(2).strip())
        elif normalized.startswith(ACTION_PREFIXES):
            results.append(line)
        elif line.endswith("!"):
            results.append(line)
        elif any(keyword in normalized for keyword in URGENCY_KEYWORDS):
            results.append(line)
    return results


def extract_action_items_detailed(text: str) -> list[ActionItemMatch]:
    results: list[ActionItemMatch] = []
    for line in _clean_lines(text):
        normalized = line.lower()
        checkbox_match = CHECKBOX_PATTERN.match(line)

        if checkbox_match:
            content = checkbox_match.group(2).strip()
            completed = checkbox_match.group(1).lower() == "x"
        elif normalized.startswith(ACTION_PREFIXES) or line.endswith("!"):
            content = line
            completed = False
        elif any(keyword in normalized for keyword in URGENCY_KEYWORDS):
            content = line
            completed = False
        else:
            continue

        content_normalized = content.lower()
        due_match = DUE_DATE_PATTERN.search(content)
        results.append(
            ActionItemMatch(
                text=content,
                completed=completed,
                priority=(
                    "high"
                    if any(keyword in content_normalized for keyword in URGENCY_KEYWORDS)
                    else "normal"
                ),
                tags=extract_hashtags(content),
                due=due_match.group(1) if due_match else None,
            )
        )
    return results
