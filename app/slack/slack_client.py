from slack_sdk import WebClient
from app.config import SLACK_BOT_TOKEN

slack_client = WebClient(token=SLACK_BOT_TOKEN)


def send_message(channel: str, text: str, thread_ts: str = None):
    slack_client.chat_postMessage(
        channel=channel,
        text=text,
        thread_ts=thread_ts
    )


def get_thread_messages(channel: str, thread_ts: str):
    resp = slack_client.conversations_replies(
        channel=channel,
        ts=thread_ts
    )

    return resp["messages"]
