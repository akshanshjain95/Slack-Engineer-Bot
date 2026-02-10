import subprocess
from app.repo.gitlab_client import create_mr

from fastapi import FastAPI, Request
import time

from app.config import LOCAL_REPO_PATH, BASE_BRANCH
from app.repo.repo import ensure_repo, list_files
from app.slack.slack_client import send_message, get_thread_messages
from app.llm.client import get_llm
from app.slack.slack_utils import extract_branch_from_messages

app = FastAPI()
processed_events = set()


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/slack/events")
async def slack_events(request: Request):
    payload = await request.json()

    if payload.get("type") == "url_verification":
        return {"challenge": payload["challenge"]}

    event_id = payload.get("event_id")

    # DEDUPE (critical)
    if event_id in processed_events:
        return {"ok": True}

    processed_events.add(event_id)

    event = payload.get("event", {})

    if event.get("bot_id"):
        return {"ok": True}

    if event.get("type") == "app_mention":
        channel = event["channel"]
        text = event.get("text", "")
        thread_ts = event.get("thread_ts") or event.get("ts")

        if "summarize" in text.lower():
            messages = get_thread_messages(channel, thread_ts)

            combined = "\n".join(m.get("text", "") for m in messages)

            llm = get_llm()
            summary = llm.summarize_thread(combined)

            send_message(channel, summary, thread_ts)
        elif "implement" in text.lower():
            ensure_repo()
            messages = get_thread_messages(channel, thread_ts)

            combined = "\n".join(m.get("text", "") for m in messages)

            branch = extract_branch_from_messages(messages)

            branch_exists = False

            if branch:
                branch_exists = True
                subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "checkout", branch])
                subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "pull", "origin", branch])
            else:
                subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "checkout", BASE_BRANCH])
                subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "pull", "origin", BASE_BRANCH])
                branch = f"slack-bot-{int(time.time())}"
                subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "checkout", "-b", branch])

            prompt = f"Implement changes based on this Slack thread:\n{combined}"

            proc = subprocess.run(
                [
                    "codex",
                    "exec",
                    "--full-auto",
                    "-C",
                    LOCAL_REPO_PATH,
                    prompt
                ],
                capture_output=True,
                text=True
            )

            print("CODEX STDOUT:")
            print(proc.stdout)

            print("CODEX STDERR:")
            print(proc.stderr)

            if proc.returncode != 0:
                raise Exception("Codex failed")

            subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "add", "."])
            subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "commit", "-m", "Bot: implement Slack thread request"])

            subprocess.check_call([
                "git",
                "-C",
                LOCAL_REPO_PATH,
                "push",
                "origin",
                branch
            ])

            if not branch_exists:
                mr_url = create_mr(branch)

                send_message(
                    channel,
                    f"""🚀 PR Created!
    
                Branch: {branch}
                Link: {mr_url}
    
                Reply in this thread to add more changes.""",
                    thread_ts
                )
            else:
                send_message(channel, "PR updated", thread_ts)

    return {"ok": True}
