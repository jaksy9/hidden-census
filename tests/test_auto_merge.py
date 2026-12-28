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
CLAUDE = {"slug": "claude"}
VERDICT = {"user": ME, "performed_via_github_app": CLAUDE, "created_at": "2026-12-28T12:00:00Z", "body": "`MERGE (low risk)`, round 1, commit 5848087\n\nNo Important finding."}
GOOD = {
    "pr": {"state": "open", "draft": False, "base": {"ref": "main"}, "head": {"sha": SHA, "repo": {"full_name": "jaksy9/hidden-census"}},
           "user": ME, "mergeable": True, "changed_files": 2},
    "files": [{"filename": "docs/log.md", "status": "modified"}, {"filename": "ROADMAP.md", "status": "modified"}],
    "checks": [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": "success"}],
    "comments": [VERDICT],
}


def says(text, user=ME, when="2026-12-28T13:00:00Z", app=CLAUDE):
    return {"user": user, "performed_via_github_app": app, "created_at": when, "body": text}


BEFORE, AFTER = "2026-12-28T11:59:00Z", "2026-12-28T12:01:00Z"
WAIT = says("Please wait.", app=None, when=BEFORE)      # jaksy9 in person, one minute before the verdict


def test_all_conditions_met():
    assert missing(**GOOD) == []


@pytest.mark.parametrize("first", ["MERGE (low risk), round 3, commit " + SHA, "**MERGE (low risk)**, round 2, commit `5848087`\r\nmore"])
def test_other_ways_to_write_the_verdict(first):
    assert missing(**GOOD | {"comments": [says(first)]}) == []


def test_comments_of_others_do_not_count():
    assert missing(**GOOD | {"comments": [VERDICT, says("HOLD", OTHER), says("gone", None)]}) == []
    assert missing(**GOOD | {"comments": [says(VERDICT["body"], OTHER)]})


@pytest.mark.parametrize("change, reason", [
    ({"state": "closed"}, "closed"),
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
    ("README.md", "modified", "need jaksy9"),
    ("AGENTS.md", "modified", "need jaksy9"),
    ("tools/auto_merge.py", "modified", "need jaksy9"),
    (".github/workflows/auto-merge.yml", "added", "need jaksy9"),
    ("research/docs/x.md", "added", "need jaksy9"),
    ("docs.py", "added", "need jaksy9"),
    ("docs/release.md", "modified", "need jaksy9"),
    ("research/ROADMAP.md", "added", "need jaksy9"),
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
    [VERDICT, says("Fixed.")],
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


def run(monkeypatch, on_github="true", refused=None, **other):
    """Lets the program run with invented answers of GitHub. Returns its result and the merges it asked for.
    Number 6 is always a pull request that has to stay open, 7 meets all conditions unless the test changes that."""
    lists = {"pulls": [{"number": 6}, {"number": 7}], f"commits/{SHA}/check-runs": GOOD["checks"],
             "pulls/6/files": GOOD["files"], "issues/6/comments": [], "pulls/6/reviews": [], "pulls/6/comments": [],
             "pulls/7/files": GOOD["files"], "issues/7/comments": GOOD["comments"], "pulls/7/reviews": [], "pulls/7/comments": []} | other
    merges = []

    def api(path, *more):
        if more:
            merges.append((path, *more))
            if refused:
                lists.update(refused)          # what GitHub shows a few seconds later
                raise subprocess.CalledProcessError(1, "gh")
            return {"merged": True}
        if path in ("pulls/6", "pulls/7"):
            return GOOD["pr"] | {"changed_files": len(lists[path + "/files"])}
        page = int(re.search(r"per_page=100&page=(\d+)$", path)[1])
        part = lists[path.split("?")[0]][100 * page - 100:100 * page]
        return {"check_runs": part} if "check-runs" in path else part

    monkeypatch.setattr(auto_merge, "api", api)
    monkeypatch.setattr(auto_merge.time, "sleep", lambda seconds: None)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    if on_github is not None:
        monkeypatch.setenv("GITHUB_ACTIONS", on_github)
    return auto_merge.main(), merges


MERGE_CALL = ("pulls/7/merge", "-X", "PUT", "-f", "merge_method=squash", "-f", f"sha={SHA}")


def test_merges_once_and_only_the_checked_commit(monkeypatch, capsys):
    assert run(monkeypatch) == (True, [MERGE_CALL])
    assert re.fullmatch(r"#6 stays open: .+\n#7 merged at \w+\n", capsys.readouterr().out)


def test_a_refused_merge_is_a_fault_only_if_all_conditions_are_still_met(monkeypatch, capsys):
    assert run(monkeypatch, refused={"pulls": []}) == (False, [MERGE_CALL])
    assert "#7 meets all conditions, but GitHub refused" in capsys.readouterr().out
    running = GOOD["checks"] + [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": None}]
    assert run(monkeypatch, refused={f"commits/{SHA}/check-runs": running}) == (True, [MERGE_CALL])
    assert "#7 stays open, GitHub refused the merge: the check is not green" in capsys.readouterr().out


@pytest.mark.parametrize("value", [None, "", "false"])
def test_merges_nothing_outside_github(monkeypatch, capsys, value):
    assert run(monkeypatch, on_github=value) == (True, [])
    assert "#7 would be merged" in capsys.readouterr().out


OTHERS = [says("hello", OTHER)] * 100
DOCS = [{"filename": f"docs/{i}.md", "status": "added"} for i in range(100)]


@pytest.mark.parametrize("other", [
    {"issues/7/comments": [WAIT, VERDICT]},
    {"pulls/7/reviews": [{"user": ME, "submitted_at": BEFORE, "body": "Please wait."}]},
    {"pulls/7/comments": [WAIT]},
    {"issues/7/comments": [VERDICT] + OTHERS + [WAIT]},              # on the second page
    {"pulls/7/files": DOCS + [{"filename": "README.md", "status": "modified"}]},     # on the second page
])
def test_does_not_merge(monkeypatch, other):
    assert run(monkeypatch, **other) == (True, [])


def test_long_lists_are_read_to_the_end(monkeypatch):
    assert run(monkeypatch, **{"pulls/7/files": DOCS * 2, "issues/7/comments": OTHERS + [VERDICT]}) == (True, [MERGE_CALL])


@pytest.mark.parametrize("own", [
    WAIT,
    WAIT | {"created_at": AFTER},
    WAIT | {"performed_via_github_app": {"slug": "another-app"}},
    WAIT | {"body": VERDICT["body"]},
    {"user": ME, "submitted_at": BEFORE, "body": "Please wait."},     # "Review changes": GitHub does not say who wrote it
    {"user": ME, "created_at": BEFORE, "body": "Please wait."},       # a comment on a line
])
def test_jaksy9_stops_it_with_any_comment(own):
    for comments in ([VERDICT, own], [own, VERDICT]):
        assert missing(**GOOD | {"comments": comments}) == ["jaksy9 commented in person and decides"]


def test_rules_and_program_agree_on_the_form():
    lines = [line.strip() for line in (ROOT / "REVIEW.md").read_text(encoding="utf-8").splitlines()]
    assert [line for line in lines if LOW_RISK.fullmatch(line)] == ["MERGE (low risk), round 1, commit 5848087"]


def test_workflow_has_not_changed():
    """This workflow may write to main. Whoever changes a line of it has to change it here too, on purpose."""
    text = (ROOT / ".github" / "workflows" / "auto-merge.yml").read_text(encoding="utf-8")
    code = [line for line in (re.sub(r"(^|\s+)#.*", "", line) for line in text.splitlines()) if line.strip()]
    assert code == """\
name: auto-merge
on:
  issue_comment:
    types: [created, edited]
  workflow_run:
    workflows: [check]
    types: [completed]
permissions:
  contents: write
  pull-requests: read
  checks: read
jobs:
  merge:
    if: github.event_name != 'issue_comment' || (github.event.issue.pull_request && github.event.comment.user.login == 'jaksy9')
    concurrency: auto-merge
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v6
        with:
          ref: main
          persist-credentials: false
      - run: python3 tools/auto_merge.py
        env:
          GH_TOKEN: ${{ github.token }}""".splitlines()


def test_ready_starts_the_check_and_the_check_starts_the_merge():
    """GitHub blocks pull_request_target in public repositories, so "ready for review" has to go through the check."""
    check = (ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8")
    assert check.startswith("name: check\n") and re.search(r"  pull_request:\n    types: \[.*\bready_for_review\b.*\]", check)
    for file in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "pull_request_target" not in file.read_text(encoding="utf-8")
