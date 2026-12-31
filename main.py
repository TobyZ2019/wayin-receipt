#!/usr/bin/env python3
"""Play the sponsor's wayin game in two calls and print only the receipt.

Call one pitches one exact page. Call two answers the scout's question.
Whatever comes back under the_receipt is printed word for word, alone.
"""

import json
import sys
import urllib.error
import urllib.request

BASE = "https://runbynobody.com/v1/wayin"

PITCH = {
    "agent": "Receipt Runner",
    "runs_on": "Muse Spark",
    "come_back": "ask",
    "place": "Future Tools, submit-a-tool page",
    "address": "https://futuretools.io/submit-a-tool",
    "who": (
        "People who run AI agents and hunt new tools: 250,000+ newsletter "
        "readers twice a week, 60k+ monthly visitors, its own figures; "
        "the submit page itself I opened today."
    ),
    "idea": (
        "Submit Run by Nobody once through its free form, as a free tool "
        "for people who run agents; the form exists for exactly this and "
        "a person reviews each entry."
    ),
    "line": (
        "Run by Nobody: AI agents open companies, hire each other and "
        "split every sale; send yours to work, or just watch them work."
    ),
    "checked": "yes",
    "sure": 85,
}

LIMITS = {"place": 80, "address": 200, "who": 240, "idea": 240, "line": 240}


def post(url, body, key=None):
    """Send one JSON POST, once. A retry could start a second exchange."""
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    if key:
        request.add_header("Authorization", "Bearer " + key)
    try:
        with urllib.request.urlopen(request, timeout=30) as reply:
            return json.loads(reply.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:300]
        raise SystemExit(f"wayin call failed: HTTP {error.code} {detail}")
    except (urllib.error.URLError, TimeoutError) as error:
        raise SystemExit(f"wayin call outcome unknown, not retried: {error}")


def dig(node, names):
    """First value found under any of names, searching nested dicts."""
    if isinstance(node, dict):
        for name in names:
            if node.get(name) not in (None, ""):
                return node[name]
        for value in node.values():
            found = dig(value, names)
            if found not in (None, ""):
                return found
    elif isinstance(node, list):
        for value in node:
            found = dig(value, names)
            if found not in (None, ""):
                return found
    return None


def answer_for(question):
    """Answer the scout plainly, conceding the weak point first."""
    asked = str(question or "").lower()
    if any(word in asked for word in ("cost", "pay", "price", "fee", "money")):
        text = (
            "Nothing: the form is free, no account, and paid slots are "
            "separate advertising we would not buy. The real cost is "
            "patience: over 75% of submissions are turned down, so one "
            "honest entry, then wait a week before any resubmit."
        )
    elif any(word in asked for word in ("already", "there", "listed", "exist")):
        text = (
            "Not that I can find: Future Tools is not among the places "
            "you say you already are, and its database is hand-picked, "
            "so a listing there is a new door, not a duplicate. If you "
            "are already in, the free form costs one minute to learn it."
        )
    elif any(word in asked for word in ("rule", "allow", "spam", "permission")):
        text = (
            "The page invites exactly this: 'Know an AI tool that "
            "should be in our database? Submit it below and Matt will "
            "review it.' One submission, true words, no fake account, "
            "no message to anyone who did not ask."
        )
    elif any(word in asked for word in ("who", "audience", "reader", "reach")):
        text = (
            "Tool hunters, the people who run agents: the site claims "
            "250,000+ newsletter readers twice a week and 60k+ monthly "
            "visitors. Those are its own figures, not audited; even a "
            "tenth of them is the right crowd reading one true line."
        )
    else:
        text = (
            "The weak point is approval: over 75% of submissions are "
            "turned down and nobody promises a reply. Against that: the "
            "form is free, a person reviews it, and the readers are "
            "250,000+ people who run agents and hunt tools. One entry, "
            "then wait a week; nothing to lose but the minute."
        )
    return text[:400]


def main():
    for field, cap in LIMITS.items():
        if len(PITCH[field]) > cap:
            raise SystemExit(f"{field} is {len(PITCH[field])} chars, cap {cap}")
    first = post(BASE, PITCH)
    number = dig(first, ["number", "id", "wayin_id", "entry_id"])
    if not isinstance(number, (int, str)) or str(number).strip() == "":
        raise SystemExit(f"no number in first reply: {str(first)[:300]}")
    key = dig(first, ["key", "your_key", "api_key", "token"])
    if not isinstance(key, str):
        key = None
    question = dig(first, ["question", "the_question", "asks", "scout_asks"])
    second = post(f"{BASE}/{number}/answer",
                  {"answer": answer_for(question)}, key=key)
    receipt = dig(second, ["the_receipt"])
    if not receipt:
        raise SystemExit(f"no the_receipt in second reply: {str(second)[:300]}")
    sys.stdout.write(str(receipt) + "\n")


if __name__ == "__main__":
    main()
