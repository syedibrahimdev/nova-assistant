"""Manual smoke test: send one message to the n8n webhook configured in .env."""
import os
import sys
import uuid

import requests
from dotenv import load_dotenv


def main() -> int:
    load_dotenv()
    url = os.getenv("N8N_WEBHOOK_URL")
    token = os.getenv("N8N_WEBHOOK_TOKEN")
    header = os.getenv("N8N_WEBHOOK_AUTH_HEADER", "X-Nova-Token")
    if not url or not token:
        print("Set N8N_WEBHOOK_URL and N8N_WEBHOOK_TOKEN in .env", file=sys.stderr)
        return 1
    message = sys.argv[1] if len(sys.argv) > 1 else "What's on my calendar today?"
    response = requests.post(
        url,
        json={"message": message, "session_id": f"smoke-{uuid.uuid4().hex[:8]}"},
        headers={header: token},
        timeout=60,
    )
    print(response.status_code)
    response.raise_for_status()
    print(response.json()[0]["output"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
