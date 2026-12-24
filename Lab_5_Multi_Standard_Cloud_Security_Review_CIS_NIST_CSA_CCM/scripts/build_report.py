#!/usr/bin/env python3
"""Consolidate multi-tool security evidence and map it to CIS / NIST / CSA CCM."""
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
EV = LAB / "evidence"
OUT = EV / "report"
XCCDF_NS = "http://checklists.nist.gov/xccdf/1.2"


def load_json(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"[warn] cannot read {path}: {exc}", file=sys.stderr)
        return None


def finding(source, layer, fid, title, severity, status):
    return {
        "source": source,
        "layer": layer,
        "id": str(fid),
        "title": " ".join(str(title or "").split())[:160],
        "severity": str(severity or "unknown").lower(),
        "status": status,
    }


def parse_oscap(path):
    out = []
    if not path.exists():
        return out
    root = ET.parse(path).getroot()
    titles = {}
    for rule in root.iter(f"{{{XCCDF_NS}}}Rule"):
        titles[rule.get("id")] = rule.findtext(f"{{{XCCDF_NS}}}title", default="")
    for rr in root.iter(f"{{{XCCDF_NS}}}rule-result"):
        res = rr.findtext(f"{{{XCCDF_NS}}}result")
        if res in ("pass", "fail"):
            rid = rr.get("idref")
            short = rid.replace("xccdf_org.ssgproject.content_rule_", "")
            out.append(finding("openscap", "host", short, titles.get(rid, short),
                               rr.get("severity"), "PASS" if res == "pass" else "FAIL"))
    return out


def parse_lynis(path):
    out = []
    if not path.exists():
        return out
    for line in path.read_text(errors="ignore").splitlines():
        if line.startswith(("warning[]=", "suggestion[]=")):
            kind, value = line.split("=", 1)
            parts = value.split("|")
            sev = "high" if kind.startswith("warning") else "low"
            out.append(finding("lynis", "host", parts[0],
                               parts[1] if len(parts) > 1 else "", sev, "FAIL"))
    return out


def parse_docker_bench(path):
    data, out = load_json(path), []
    if not data:
        return out
    for section in data.get("tests", []):
        for r in section.get("results", []):
            if r.get("result") in ("PASS", "WARN"):
                out.append(finding("docker-bench", "container", r.get("id"),
                                   r.get("desc"), "medium",
                                   "PASS" if r["result"] == "PASS" else "FAIL"))
    return out


def parse_kube_bench(path):
    data, out = load_json(path), []
    if not data:
        return out
    for ctl in data.get("Controls", []):
        for grp in ctl.get("tests", []):
            for r in grp.get("results", []):
                if r.get("status") in ("PASS", "FAIL"):
                    out.append(finding("kube-bench", "kubernetes",
                                       r.get("test_number"), r.get("test_desc"),
                                       "medium", r["status"]))
    return out


def parse_kubescape(path):
    data, out = load_json(path), []
    if not data:
        return out
    controls = (data.get("summaryDetails") or {}).get("controls") or {}
    for cid, c in controls.items():
        status = (c.get("status") or
                  (c.get("statusInfo") or {}).get("status") or "").lower()
        if status not in ("passed", "failed"):
            continue
        factor = c.get("scoreFactor") or 0
        sev = "high" if factor >= 7 else "medium" if factor >= 4 else "low"
        out.append(finding("kubescape", "kubernetes", cid, c.get("name"),
                           sev, "PASS" if status == "passed" else "FAIL"))
    return out


def parse_checkov(path):
    data, out = load_json(path), []
    if data is None:
        return out
    for rep in data if isinstance(data, list) else [data]:
        res = rep.get("results", {})
        for key, status in (("passed_checks", "PASS"), ("failed_checks", "FAIL")):
            for c in res.get(key, []):
                out.append(finding("checkov", "iac", c.get("check_id"),
                                   f'{c.get("check_name")} [{c.get("resource")}]',
                                   c.get("severity"), status))
    return out


def parse_trivy_config(path):
    data, out = load_json(path), []
    if not data:
        return out
    for r in data.get("Results") or []:
        for m in r.get("Misconfigurations") or []:
            out.append(finding("trivy", "iac", m.get("ID"),
                               f'{m.get("Title")} [{r.get("Target")}]',
                               m.get("Severity"),
                               "PASS" if m.get("Status") == "PASS" else "FAIL"))
    return out


def parse_kics(path):
    data, out = load_json(path), []
    if not data:
        return out
    for q in data.get("queries") or []:
        if q.get("severity") in ("INFO", "TRACE"):
            continue
        for f in q.get("files") or []:
            out.append(finding("kics", "iac", q.get("query_id", "")[:8],
                               f'{q.get("query_name")} [{f.get("resource_type", "")}.{f.get("resource_name", "")}]',
                               q.get("severity"), "FAIL"))
    return out


def parse_conftest(path, layer):
    data, out = load_json(path), []
    if not data:
        return out
    for r in data:
        for fl in r.get("failures") or []:
            out.append(finding("conftest", layer, "org-policy",
                               fl.get("msg"), "high", "FAIL"))
    return out


# ---------------- classification and status ----------------
def classify(f, themes):
    """Return the first matching theme ID, respecting mapping order."""
    text = f"{f['id']} {f['title']}"
    for theme in themes:
        for pattern in theme["patterns"]:
            if re.search(pattern, text, re.IGNORECASE):
                return theme["id"]
    return "unmapped"


def theme_status(passed, failed):
    """Return the compliance status for a theme."""
    if passed == 0 and failed == 0:
        return "No evidence"
    if failed == 0:
        return "Compliant"
    if passed == 0:
        return "Gap"
    return "Partial"


# ---------------- main ----------------
def collect():
    sources = [
        parse_oscap(EV / "host/oscap-after.xml"),
        parse_lynis(EV / "host/lynis-after.dat"),
        parse_docker_bench(EV / "docker/bench-after.log.json"),
        parse_kube_bench(EV / "k8s/kube-bench.json"),
        parse_kubescape(EV / "k8s/kubescape-cluster-nsa.json"),
        parse_checkov(EV / "iac/checkov-after.json"),
        parse_trivy_config(EV / "iac/trivy-config-after.json"),
        parse_kics(EV / "iac/kics-after.json"),
        parse_conftest(EV / "iac/conftest-after.json", "iac"),
        parse_conftest(EV / "k8s/conftest-k8s.json", "kubernetes"),
    ]
    return [f for group in sources for f in group], sum(1 for g in sources if g)


def main():
    mapping = json.loads((LAB / "scripts/mapping.json").read_text())
    themes = mapping["themes"]
    findings, n_sources = collect()

    for f in findings:
        f["theme"] = classify(f, themes)

    OUT.mkdir(parents=True, exist_ok=True)

    with open(OUT / "findings.csv", "w", newline="") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=["source", "layer", "id", "title",
                        "severity", "status", "theme"]
        )
        w.writeheader()
        w.writerows(findings)

    stats = defaultdict(
        lambda: {"PASS": 0, "FAIL": 0, "layers": defaultdict(int)}
    )

    for f in findings:
        s = stats[f["theme"]]
        s[f["status"]] += 1
        if f["status"] == "FAIL":
            s["layers"][f["layer"]] += 1

    summary = {
        "generated": datetime.now(timezone.utc).isoformat(),
        "total_findings": len(findings),
        "evidence_sources": n_sources,
        "themes": {}
    }

    md = [
        "# Acme Payments - Multi-Standard Control Matrix",
        "",
        f"Generated: {summary['generated']}  ",
        f"Findings analysed: {len(findings)} from {n_sources} evidence sources",
        "",
        "| Theme | CIS | NIST 800-53 r5 | CSA CCM v4 | Pass | Fail | Fails by layer | Status |",
        "|---|---|---|---|---|---|---|---|"
    ]

    print(f"Collected {len(findings)} findings from {n_sources} evidence sources\n")
    print(f"{'theme':<22}{'pass':>6}{'fail':>6}  status")

    all_themes = themes + [
        {"id": "unmapped", "name": "Unmapped",
         "cis": [], "nist": [], "ccm": []}
    ]

    for t in all_themes:
        s = stats[t["id"]]
        st = theme_status(s["PASS"], s["FAIL"])
        layers = ", ".join(
            f"{k}:{v}" for k, v in sorted(s["layers"].items())
        ) or "-"

        summary["themes"][t["id"]] = {
            "pass": s["PASS"],
            "fail": s["FAIL"],
            "status": st
        }

        md.append(
            f"| {t['name']} | {'; '.join(t['cis'])} | "
            f"{', '.join(t['nist'])} | {', '.join(t['ccm'])} | "
            f"{s['PASS']} | {s['FAIL']} | {layers} | {st} |"
        )
        print(f"{t['id']:<22}{s['PASS']:>6}{s['FAIL']:>6}  {st}")

    high = [
        f for f in findings
        if f["status"] == "FAIL"
        and f["severity"] in ("high", "critical")
    ]

    md += [
        "",
        "## Open high/critical findings (max 25)",
        "",
        "| Source | Layer | ID | Title | Theme |",
        "|---|---|---|---|---|"
    ]

    md += [
        f"| {f['source']} | {f['layer']} | {f['id']} | "
        f"{f['title']} | {f['theme']} |"
        for f in high[:25]
    ]

    (OUT / "control-matrix.md").write_text("\n".join(md) + "\n")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))

    print(f"\nWrote {OUT/'findings.csv'}, "
          f"{OUT/'control-matrix.md'}, {OUT/'summary.json'}")


if __name__ == "__main__":
    main()
