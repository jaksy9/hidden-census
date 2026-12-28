import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import auto_merge  # noqa: E402
from auto_merge import LOW_RISK, missing  # noqa: E402

SHA = "5848087" + "a" * 33
ME, OTHER = {"login": "jaksy9"}, {"login": "somebody"}
VERDICT = {"user": ME, "created_at": "2026-12-28T12:00:00Z", "body": "`MERGE (low risk)`, round 1, commit 5848087\n\nNo Important finding."}
GOOD = {
    "pr": {"draft": False, "base": {"ref": "main"}, "head": {"sha": SHA, "repo": {"full_name": "jaksy9/hidden-census"}},
           "user": ME, "mergeable": True, "changed_files": 2},
    "files": [{"filename": "docs/log.md", "status": "modified"}, {"filename": "ROADMAP.md", "status": "modified"}],
    "checks": [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": "success"}],
    "comments": [VERDICT],
}


def says(text, user=ME, when="2026-12-28T13:00:00Z"):
    return {"user": user, "created_at": when, "body": text}


def test_all_conditions_met():
    assert missing(**GOOD) == []


@pytest.mark.parametrize("first", ["MERGE (low risk), round 3, commit " + SHA, "**MERGE (low risk)**, round 2, commit `5848087`\r\nmore"])
def test_other_ways_to_write_the_verdict(first):
    assert missing(**GOOD | {"comments": [says(first)]}) == []


def test_comments_of_others_do_not_count():
    assert missing(**GOOD | {"comments": [VERDICT, says("HOLD", OTHER), says("gone", None)]}) == []
    assert missing(**GOOD | {"comments": [says(VERDICT["body"], OTHER)]})


@pytest.mark.parametrize("change, reason", [
    ({"draft": True}, "draft"),
    ({"base": {"ref": "other"}}, "into main"),
    ({"head": {"sha": SHA, "repo": {"full_name": "somebody/hidden-census"}}}, "not in this repository"),
    ({"head": {"sha": SHA, "repo": None}}, "not in this repository"),
    ({"user": OTHER}, "not opened by"),
    ({"mergeable": False}, "conflicts"),
    ({"changed_files": 3001}, "not complete"),
    ({"head": {"sha": "b" * 40, "repo": {"full_name": "jaksy9/hidden-census"}}}, "older commit"),
])
def test_pull_request(change, reason):
    why = missing(**GOOD | {"pr": GOOD["pr"] | change})
    assert len(why) == 1 and reason in why[0]


@pytest.mark.parametrize("name, status, reason", [
    ("README.md", "modified", "outside"),
    ("AGENTS.md", "modified", "outside"),
    ("tools/auto_merge.py", "modified", "outside"),
    (".github/workflows/auto-merge.yml", "added", "outside"),
    ("research/docs/x.md", "added", "outside"),
    ("docs.py", "added", "outside"),
    ("research/ROADMAP.md", "added", "outside"),
    ("docs/number-check.md", "removed", "deleted or moved"),
    ("docs/counts.csv", "renamed", "deleted or moved"),   # moved from open_map/ into docs/
])
def test_files(name, status, reason):
    files = [GOOD["files"][0], {"filename": name, "status": status}]
    why = missing(**GOOD | {"files": files})
    assert len(why) == 1 and reason in why[0]


def test_no_files():
    assert missing(**GOOD | {"files": [], "pr": GOOD["pr"] | {"changed_files": 0}})


@pytest.mark.parametrize("checks", [
    [],
    [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": "failure"}],
    [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": None}],         # still running
    [{"name": "check", "app": {"slug": "another-app"}, "conclusion": "success"}],
    [{"name": "merge", "app": {"slug": "github-actions"}, "conclusion": "success"}],
    GOOD["checks"] + [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": "failure"}],
])
def test_check_not_green(checks):
    assert missing(**GOOD | {"checks": checks}) == ["the check is not green on the newest commit"]


@pytest.mark.parametrize("comments", [
    [],
    [VERDICT, says("HOLD (low risk), round 2, commit 5848087")],
    [VERDICT, says("Please wait.")],
    [VERDICT, {"user": ME, "submitted_at": "2026-12-28T13:00:00Z", "body": "Not yet."}],   # written in "Review changes"
    [says("HOLD (low risk), round 2, commit 5848087"), VERDICT],                             # the order of the list does not matter
    [says("MERGE (normal risk), round 1, commit 5848087")],
    [says("MERGE (high risk), round 1, commit 5848087")],
    [says("MERGE (low risk), round 1")],
    [says("MERGE (low risk), round 1, commit 5848087, but read point 2")],
    [says("Not MERGE (low risk), round 1, commit 5848087")],
    [says("> MERGE (low risk), round 1, commit 5848087")],
])
def test_verdict_missing(comments):
    why = missing(**GOOD | {"comments": comments})
    assert len(why) == 1 and "newest comment" in why[0]


def run(monkeypatch, dry_run=False, refused=False, **other):
    """Lets the program run with invented answers of GitHub. Returns its result and the merges it asked for."""
    lists = {"pulls": [{"number": 7}], "pulls/7/files": GOOD["files"], f"commits/{SHA}/check-runs": GOOD["checks"],
             "issues/7/comments": GOOD["comments"], "pulls/7/reviews": [], "pulls/7/comments": []} | other
    merges = []

    def api(path, *more):
        if more:
            merges.append((path, *more))
            if refused:
                raise subprocess.CalledProcessError(1, "gh")
            return {"merged": True}
        if path == "pulls/7":
            return GOOD["pr"] | {"changed_files": len(lists["pulls/7/files"])}
        page = int(re.search(r"per_page=100&page=(\d+)$", path)[1])
        part = lists[path.split("?")[0]][100 * page - 100:100 * page]
        return {"check_runs": part} if "check-runs" in path else part

    monkeypatch.setattr(auto_merge, "api", api)
    return auto_merge.main(dry_run), merges


MERGE_CALL = ("pulls/7/merge", "-X", "PUT", "-f", "merge_method=squash", "-f", f"sha={SHA}")


def test_merges_once_and_only_the_checked_commit(monkeypatch):
    assert run(monkeypatch) == (True, [MERGE_CALL])
    assert run(monkeypatch, refused=True) == (False, [MERGE_CALL])
    assert run(monkeypatch, dry_run=True) == (True, [])


OTHERS = [says("hello", OTHER)] * 100
DOCS = [{"filename": f"docs/{i}.md", "status": "added"} for i in range(100)]


@pytest.mark.parametrize("other", [
    {"issues/7/comments": [VERDICT, says("Please wait.")]},
    {"pulls/7/reviews": [{"user": ME, "submitted_at": "2026-12-28T13:00:00Z", "body": "Please wait."}]},
    {"pulls/7/comments": [says("Please wait.")]},
    {"issues/7/comments": [VERDICT] + OTHERS + [says("Please wait.")]},              # on the second page
    {"pulls/7/files": DOCS + [{"filename": "README.md", "status": "modified"}]},     # on the second page
])
def test_does_not_merge(monkeypatch, other):
    assert run(monkeypatch, **other) == (True, [])


def test_long_lists_are_read_to_the_end(monkeypatch):
    assert run(monkeypatch, **{"pulls/7/files": DOCS * 2, "issues/7/comments": OTHERS + [VERDICT]}) == (True, [MERGE_CALL])


def test_rules_and_program_agree_on_the_form():
    lines = [line.strip() for line in (ROOT / "REVIEW.md").read_text(encoding="utf-8").splitlines()]
    assert [line for line in lines if LOW_RISK.fullmatch(line)] == ["MERGE (low risk), round 1, commit 5848087"]


def test_workflow_runs_only_code_from_main():
    text = (ROOT / ".github" / "workflows" / "auto-merge.yml").read_text(encoding="utf-8")
    code = re.sub(r"#.*", "", text)
    assert re.findall(r"uses: (.*)", code) == ["actions/checkout@v6"]
    assert re.findall(r"ref: (.*)", code) == ["main"]
    assert re.findall(r"- run: (.*)", code) == ["python3 tools/auto_merge.py"]
