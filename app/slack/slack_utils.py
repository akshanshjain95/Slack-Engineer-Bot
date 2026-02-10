import re

def extract_branch_from_messages(messages):
    for m in messages:
        # only bot messages
        if not m.get("bot_id"):
            continue

        text = m.get("text", "")

        match = re.search(r"Branch:\s*([^\s]+)", text)
        if match:
            return match.group(1)

    return None

