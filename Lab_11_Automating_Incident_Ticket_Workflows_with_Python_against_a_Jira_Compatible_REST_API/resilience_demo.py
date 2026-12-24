import os
#!/usr/bin/env python3
import time
import requests
from jira_client import JiraAPIError, JiraClient
from resilience import build_resilient_session

WM = "http://127.0.0.1:8080"
ADMIN = f"{WM}/__admin"
USER, TOKEN = "aiops-bot", os.environ["JIRA_TOKEN"]


def reset():
    requests.post(f"{ADMIN}/scenarios/reset", timeout=5).raise_for_status()
    requests.delete(f"{ADMIN}/requests", timeout=5).raise_for_status()


def attempts(path):
    r = requests.post(f"{ADMIN}/requests/count",
                      json={"method": "GET", "url": path}, timeout=5)
    r.raise_for_status()
    return r.json()["count"]


reset()
plain = JiraClient(WM, USER, TOKEN)
try:
    plain.get_issue("OPS-99")
    print("[1] plain session      -> unexpected success")
except JiraAPIError as exc:
    print(f"[1] plain session      -> JiraAPIError: {exc}")
print(f"    attempts seen by server: {attempts('/rest/api/2/issue/OPS-99')}")

reset()
resilient = JiraClient(WM, USER, TOKEN, session=build_resilient_session())
t0 = time.monotonic()
issue = resilient.get_issue("OPS-99")
print(f"[2] resilient session  -> {issue['key']} '{issue['fields']['summary']}' "
      f"after {attempts('/rest/api/2/issue/OPS-99')} attempts in {time.monotonic() - t0:.1f}s")

t0 = time.monotonic()
try:
    JiraClient(WM, USER, TOKEN, timeout=2).get_issue("OPS-SLOW")
except requests.exceptions.ReadTimeout:
    print(f"[3] timeout            -> ReadTimeout after {time.monotonic() - t0:.1f}s")

reset()
t0 = time.monotonic()
try:
    JiraClient(WM, USER, TOKEN, session=build_resilient_session(total=2)).get_issue("OPS-DOWN")
except requests.exceptions.RetryError:
    print(f"[4] always down        -> RetryError after {attempts('/rest/api/2/issue/OPS-DOWN')} "
          f"attempts in {time.monotonic() - t0:.1f}s")
