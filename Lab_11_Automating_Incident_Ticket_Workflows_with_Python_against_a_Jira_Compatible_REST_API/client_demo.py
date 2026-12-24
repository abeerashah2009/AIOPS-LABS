#!/usr/bin/env python3
import os
from jira_client import JiraAPIError, JiraClient

c = JiraClient.from_env()
print("Server:", c.server_info()["version"])

created = c.create_issue(
    "Disk usage 91% on db-01", "Raised by client_demo.py",
    priority="High", labels=["demo", "host-db-01"]
)
key = created["key"]
print("Created:", key)

issue = c.get_issue(key)
print("Status:", issue["fields"]["status"]["name"],
      "| Priority:", issue["fields"]["priority"]["name"])

c.add_comment(key, "Investigating: log rotation suspected.")
c.transition(key, "Start Progress")
print("After transition:", c.get_issue(key)["fields"]["status"]["name"])
print("Search hits:", [i["key"] for i in c.search("project = OPS AND labels = demo")])

checks = [
    ("404", lambda: c.get_issue("OPS-9999")),
    ("400", lambda: c.create_issue("", "no summary")),
    ("401", lambda: JiraClient(
        os.environ["JIRA_URL"], "aiops-bot", "wrong"
    ).get_issue(key)),
    ("JQL", lambda: list(c.search("projct = OPS"))),
]
for label, call in checks:
    try:
        call()
        print(label, "unexpectedly succeeded")
    except JiraAPIError as exc:
        print(f"{label} -> {exc}")

try:
    c.transition(key, "Close")
except ValueError as exc:
    print("Workflow ->", exc)
