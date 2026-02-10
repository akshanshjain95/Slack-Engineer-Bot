import os
from dotenv import load_dotenv

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
REPO_URL = "https://gitlab.com/ontic-technologies/engineering/backend/ontic-enterprise.git"
LOCAL_REPO_PATH = "/tmp/slack-engineer-bot/ontic"
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN")
GITLAB_PROJECT_ID = os.getenv("GITLAB_PROJECT_ID")
BASE_BRANCH = "live"