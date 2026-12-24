import pandas as pd

def mttr_by_priority(df):
    resolved = df[df["resolved"].notna()]
    table = (resolved.groupby("priority")
             .agg(resolved=("key", "count"),
                  mttr_hours=("resolution_hours", "mean"),
                  breaches=("breached", "sum"))
             .reindex(PRIORITY_ORDER)
             .reset_index())
    table["mttr_hours"] = table["mttr_hours"].round(2)
    table["breaches"] = table["breaches"].astype(int)
    table.insert(3, "sla_hours", table["priority"].map(SLA_HOURS))
    return table


def open_by_service(df):
    open_df = df[df["status"].isin(OPEN_STATUSES)]
    return (open_df.groupby("service")
            .agg(open_incidents=("key", "count"), oldest_created=("created", "min"))
            .reset_index()
            .sort_values("open_incidents", ascending=False))


def escalate_stale(jira, df, now):
    open_df = df[df["status"].isin(OPEN_STATUSES)].copy()
    age_hours = (now - open_df["created"]).dt.total_seconds() / 3600
    already = open_df["labels"].apply(lambda labels: ESCALATION_LABEL in labels)
    stale = open_df[(age_hours > open_df["sla_hours"]) & ~already].sort_values("created")
    escalated = []
    for key in stale["key"]:
        issue = jira.issue(key)
        issue.update(fields={"labels": list(issue.fields.labels) + [ESCALATION_LABEL]})
        jira.add_comment(key, f"SLA of {SLA_HOURS[issue.fields.priority.name]}h breached; "
                              "escalated automatically by report.py.")
        escalated.append(key)
    return escalated
