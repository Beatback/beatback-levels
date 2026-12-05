from requests import get, post
from requests_toolbelt import MultipartEncoder
from base64 import b64decode
from io import BytesIO
from json import dumps
from os import environ
from subprocess import run, PIPE

REPO = environ.get("REPO")
PR = environ.get("PR")
WEBHOOK_URL = environ.get("WEBHOOK_URL")

exec_shell = lambda cmd: run(cmd, stdout=PIPE).stdout.decode("utf-8").rstrip()

prname = exec_shell(["gh", "pr", "view", PR, "--json", "title", "-q", ".title", "-R", REPO])
if not prname.startswith("[AUTOMATED] Add level: "): exit(0)

infofile = [i for i in exec_shell(["gh", "pr", "diff", PR, "--name-only", "-R", REPO]).splitlines() if i.endswith(".json")][0]
levelinfo = get(f"https://raw.githubusercontent.com/Beatback/beatback-levels/refs/heads/main/{infofile}").json()

multipart = MultipartEncoder(
    fields={
        "payload_json": (None, dumps({
            "content": None,
            "avatar_url": "https://avatars.githubusercontent.com/in/5646716?v=4",
            "username": "DJ Merger",
            "embeds": [
                {
                    "type": "rich",
                    "title": "New level published!",
                    "url": f"https://github.com/Beatback/beatback-levels/pull/{PR}",
                    "description": f"**{levelinfo['name']} by {levelinfo['author']}**\n\n{levelinfo['description']}",
                    "color": 3573715,
                    "content_scan_version": 0,
                    "thumbnail": {
                        "url": "attachment://icon.png"
                    },
                    "footer": {
                        "text": f"♫ {levelinfo['track']}"
                    },
                }
            ]
        }), "application/json"),
        "files[0]": ("icon.png", BytesIO(b64decode(
            levelinfo["icon"]
        )), "image/png")
    }
)
post(
    WEBHOOK_URL,
    headers={"Content-Type": multipart.content_type},
    data=multipart
)
