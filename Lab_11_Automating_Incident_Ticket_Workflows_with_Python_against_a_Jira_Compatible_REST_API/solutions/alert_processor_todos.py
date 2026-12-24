"""Reference implementation for Task 4 TODOs."""
def find_open_ticket(jira, label: str):
    jql = f'project = OPS AND labels = "{label}" AND status not in {OPEN_EXCLUDE}'
    found = jira.search_issues(jql, maxResults=1)
    return found[0].key if found else None

# process_alert decision logic:
# if status == "firing" and existing is None:
#     new_issue = jira.create_issue(fields=build_fields(alert))
#     return "CREATE", new_issue.key
# if status == "firing" and existing:
#     jira.add_comment(existing, f"Alert {name} re-fired at {alert.get('startsAt')}: {summary}")
#     return "COMMENT", existing
# if status == "resolved" and existing:
#     jira.transition_issue(existing, "Resolve",
#         comment=f"Alert cleared at {alert.get('endsAt')}. Auto-resolved by alert_processor.")
#     return "RESOLVE", existing
# return "SKIP", None
