"""Pass only when every workflow this pull request triggers has succeeded.

Waiting only for the runs that are already listed could pass before the other
runs are registered. So the expected workflows are first derived from their
`paths` filters and the changed files, and each of them must show up.
Anything the script does not understand fails the gate.
"""

import glob
import json
import os
import re
import sys
import time
import urllib.request

import yaml

SELF = ".github/workflows/gate.yml"
PASSING = {"success", "skipped", "neutral"}
POLL_SECONDS = 20
SETTLE_SECONDS = 90  # also catches runs that the filters did not predict
MISSING_SECONDS = 600  # an expected run that never appears fails the gate
DEADLINE_SECONDS = 55 * 60


def to_regex(pattern):
    """Translate the subset of GitHub path patterns used here (`*`, `**`)."""
    if re.search(r"[?+\[\]{}\\]", pattern):
        raise ValueError(f"unsupported path pattern: {pattern}")
    parts = re.split(r"(\*\*/|\*\*|\*)", pattern)
    wildcards = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*"}
    return "".join(wildcards.get(p, re.escape(p)) for p in parts)


def matches(path, patterns):
    """Later patterns win; a leading `!` excludes, as on GitHub."""
    matched = False
    for pattern in patterns:
        negated = pattern.startswith("!")
        if re.fullmatch(to_regex(pattern.lstrip("!")), path):
            matched = not negated
    return matched


def triggered(workflow, files):
    """Whether a parsed workflow file runs for a pull request changing `files`."""
    # YAML 1.1 reads the key `on` as the boolean True.
    on = workflow.get("on", workflow.get(True))
    if isinstance(on, str):
        return on == "pull_request"
    if isinstance(on, list):
        return "pull_request" in on
    if "pull_request" not in on:
        return False
    config = on["pull_request"] or {}
    unsupported = set(config) - {"paths"}
    if unsupported:
        raise ValueError(f"unsupported pull_request filters: {sorted(unsupported)}")
    if "paths" not in config:
        return True
    return any(matches(f, config["paths"]) for f in files)


def expected_workflows(files):
    expected = set()
    for name in glob.glob(".github/workflows/*.yml") + glob.glob(".github/workflows/*.yaml"):
        path = name.replace(os.sep, "/")
        if path == SELF:
            continue
        with open(path, encoding="utf-8") as handle:
            if triggered(yaml.safe_load(handle), files):
                expected.add(path)
    return expected


def api(url):
    request = urllib.request.Request(
        f"{os.environ['GITHUB_API_URL']}/repos/{os.environ['GITHUB_REPOSITORY']}/{url}",
        headers={
            "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
            "Accept": "application/vnd.github+json",
        },
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except OSError as error:
            if attempt == 4:
                raise
            print(f"API request failed, retrying: {error}")
            time.sleep(10 * (attempt + 1))


def pages(url, key=None):
    page = 1
    while True:
        separator = "&" if "?" in url else "?"
        body = api(f"{url}{separator}per_page=100&page={page}")
        items = body[key] if key else body
        yield from items
        if len(items) < 100:
            return
        page += 1


def latest_runs(head_sha):
    """The newest pull_request run of each other workflow for this commit."""
    runs = {}
    for run in pages(f"actions/runs?head_sha={head_sha}&event=pull_request", "workflow_runs"):
        path = run["path"].split("@")[0]
        if path != SELF and (path not in runs or run["id"] > runs[path]["id"]):
            runs[path] = run
    return runs


def main():
    head_sha = os.environ["HEAD_SHA"]
    files = [f["filename"] for f in pages(f"pulls/{os.environ['PR_NUMBER']}/files")]
    disabled = {w["path"] for w in pages("actions/workflows", "workflows") if w["state"] != "active"}
    expected = expected_workflows(files) - disabled
    print(f"{len(files)} changed file(s); expected workflows: {sorted(expected) or 'none'}")

    start = time.monotonic()
    while True:
        runs = latest_runs(head_sha)
        elapsed = time.monotonic() - start
        failed = {
            path: run for path, run in runs.items()
            if run["status"] == "completed" and run["conclusion"] not in PASSING
        }
        if failed:
            for path, run in sorted(failed.items()):
                print(f"::error::{path}: {run['conclusion']} {run['html_url']}")
            return 1
        missing = sorted(expected - set(runs))
        pending = sorted(p for p, r in runs.items() if r["status"] != "completed")
        if not missing and not pending and elapsed >= SETTLE_SECONDS:
            for path, run in sorted(runs.items()):
                print(f"{path}: {run['conclusion']}")
            print("gate passed")
            return 0
        if missing and elapsed >= MISSING_SECONDS:
            print(f"::error::expected workflows never started: {missing}")
            return 1
        if elapsed >= DEADLINE_SECONDS:
            print(f"::error::timed out; pending: {pending}, missing: {missing}")
            return 1
        print(f"waiting after {elapsed:.0f}s; pending: {pending}, missing: {missing}")
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    sys.exit(main())
