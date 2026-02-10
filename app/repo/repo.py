import os
import subprocess
from app.config import REPO_URL, LOCAL_REPO_PATH, GITLAB_TOKEN, BASE_BRANCH


def ensure_repo():
    if not os.path.exists(LOCAL_REPO_PATH):
        os.makedirs(os.path.dirname(LOCAL_REPO_PATH), exist_ok=True)

        url = REPO_URL.replace(
            "https://",
            f"https://oauth2:{GITLAB_TOKEN}@"
        )

        subprocess.check_call(["git", "clone", url, LOCAL_REPO_PATH])
        subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "checkout", BASE_BRANCH])

    else:
        subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "checkout", BASE_BRANCH])

    subprocess.check_call(["git", "-C", LOCAL_REPO_PATH, "pull", "origin", BASE_BRANCH])

def list_files():
    out = subprocess.check_output(
        ["git", "-C", LOCAL_REPO_PATH, "ls-files"]
    )
    return out.decode()
