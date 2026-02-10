import gitlab
from app.config import GITLAB_TOKEN, GITLAB_PROJECT_ID, BASE_BRANCH

gl = gitlab.Gitlab("https://gitlab.com", private_token=GITLAB_TOKEN)

def create_mr(branch):
    project = gl.projects.get(GITLAB_PROJECT_ID)

    mr = project.mergerequests.create({
        "source_branch": branch,
        "target_branch": BASE_BRANCH,
        "title": "Slack Engineer Bot changes",
        "description": "Auto-generated from Slack thread"
    })

    return mr.web_url
