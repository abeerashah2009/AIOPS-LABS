#!/usr/bin/env python3
"""Summarise pytest JUnit XML reports."""
import argparse
import sys
import xml.etree.ElementTree as ET


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("reports", nargs="+")
    args = ap.parse_args()
    bad = 0

    for path in args.reports:
        root = ET.parse(path).getroot()
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))

        for suite in suites:
            failures = int(suite.get("failures", 0))
            errors = int(suite.get("errors", 0))
            bad += failures + errors
            print(
                f"{path}: tests={suite.get('tests')} "
                f"failures={failures} errors={errors} "
                f"skipped={suite.get('skipped')} "
                f"time={float(suite.get('time', 0)):.1f}s"
            )
            cases = sorted(
                suite.iter("testcase"),
                key=lambda c: float(c.get("time", 0)),
                reverse=True,
            )
            for case in cases[:3]:
                print(
                    f"    slowest: {case.get('classname')}::"
                    f"{case.get('name')} {float(case.get('time', 0)):.2f}s"
                )

    return 1 if args.strict and bad else 0


if __name__ == "__main__":
    sys.exit(main())
