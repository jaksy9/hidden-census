import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import auto_merge  # noqa: E402
from auto_merge import least_risk, missing  # noqa: E402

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
    "on_main": [],
}


def says(text, user=ME, when="2026-12-28T13:00:00Z", app=CLAUDE):
    return {"user": user, "performed_via_github_app": app, "created_at": when, "body": text}


def changed(*names, status="modified"):
    """The conditions of a pull request that changes these files, everything else as in GOOD."""
    return GOOD | {"files": [{"filename": n, "status": status} for n in names], "pr": GOOD["pr"] | {"changed_files": len(names)}}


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


@pytest.mark.parametrize("name, risk", [
    ("ROADMAP.md", "low"), ("docs/log.md", "low"), ("docs/deep/er.csv", "low"),
    ("README.md", "normal"), ("AGENTS.md", "high"), ("tests/test_china.py", "normal"), ("tools/check_repo.py", "normal"),
    ("docs.py", "normal"), ("research/docs/x.md", "normal"), ("research/ROADMAP.md", "normal"),
    ("open_map/README.md", "normal"), ("open_map/how_it_was_made/tests.py", "normal"), ("open_map/how_it_was_made/older_counts.csv", "high"),
    ("open_map/counts.csv", "high"), ("open_map/range.json", "high"), ("open_map/cells.csv.gz", "high"),
    ("hidden_census/openmap.py", "high"), ("DATA_LICENCES.md", "high"), ("LICENSE", "high"), ("docs/release.md", "high"), (".mcp.json", "high"),
    ("REVIEW.md", "jaksy9"), ("CLAUDE.md", "jaksy9"), ("docs/claude.md", "jaksy9"), ("docs/CLAUDE.local.md", "jaksy9"), (".claude/agents/reviewer.md", "jaksy9"),
    ("docs/.claude/settings.json", "jaksy9"), (".github/workflows/auto-merge.yml", "jaksy9"), (".github/dependabot.yml", "jaksy9"),
    ("tools/auto_merge.py", "jaksy9"), ("tests/test_auto_merge.py", "jaksy9"),
])
def test_least_risk_of_a_file(name, risk):
    assert least_risk({"filename": name, "status": "modified"}) == least_risk({"filename": name, "status": "added"}) == risk
    gone = "jaksy9" if risk == "jaksy9" else "high"
    assert least_risk({"filename": name, "status": "removed"}) == gone
    assert least_risk({"filename": "docs/new.md", "previous_filename": name, "status": "renamed"}) == gone
    assert least_risk({"filename": name, "previous_filename": "docs/old.md", "status": "renamed"}) == gone


def verdict(text, minute, second=False, commit="5848087"):
    """A verdict such as "MERGE high". A larger minute is a later comment."""
    word, risk = text.rsplit(" ", 1)
    return says(f"{word} ({risk} risk){', second review' if second else ''}, round 1, commit {commit}", when=f"2026-12-28T13:{minute:02}:00Z")


FIRST, SECOND = verdict("MERGE high", 1), verdict("MERGE high", 2, second=True)
OLD = "1234567"


@pytest.mark.parametrize("files, comments", [
    (["tools/check_repo.py", "docs/log.md"], [verdict("MERGE normal", 1)]),
    (["tools/check_repo.py"], [verdict("HOLD high", 1, commit=OLD), verdict("MERGE normal", 2)]),          # the risk was taken out
    (["docs/log.md"], [verdict("MERGE normal", 1)]),                                                       # the reviewer may say more
    (["open_map/counts.csv"], [FIRST, SECOND]),
    (["open_map/counts.csv"], [SECOND, verdict("MERGE high", 3)]),                                         # both at the same time
    (["open_map/counts.csv"], [verdict("MERGE high", 1, commit=OLD), SECOND]),
    (["open_map/counts.csv"], [verdict("MERGE high", 0, commit=OLD), verdict("HOLD high", 1, second=True, commit=OLD), SECOND]),
    (["docs/log.md"], [FIRST, SECOND]),
])
def test_what_the_reviews_recommend_is_merged(files, comments):
    assert missing(**changed(*files) | {"comments": comments}) == []


@pytest.mark.parametrize("files, comments, reason", [
    (["tools/check_repo.py"], [VERDICT], "says low risk, but 'tools/check_repo.py' is at least normal"),
    (["docs/log.md", "docs/release.md"], [VERDICT], "says low risk, but 'docs/release.md' is at least high"),
    (["docs/log.md", "open_map/counts.csv"], [verdict("MERGE normal", 1)], "says normal risk, but 'open_map/counts.csv' is at least high"),
    (["open_map/counts.csv"], [FIRST], "needs a first and a second"),
    (["tools/check_repo.py"], [verdict("MERGE normal", 1), SECOND], "that both say so"),           # only the second one saw the risk
    (["tools/check_repo.py"], [FIRST, verdict("MERGE normal", 2, second=True)], "that both say so"),
    (["open_map/counts.csv"], [verdict("MERGE low", 1, commit=OLD), SECOND], "that both say so"),   # the first one never saw the table
    (["open_map/counts.csv"], [SECOND], "needs a first and a second"),
    (["docs/log.md"], [FIRST], "needs a first and a second"),
    (["tools/check_repo.py"], [verdict("MERGE high", 1), verdict("MERGE high", 2)], "needs a first and a second"),     # the first one, twice
    (["open_map/counts.csv"], [verdict("MERGE high", 1, second=True, commit=OLD), verdict("MERGE high", 2)], "the second one of the newest"),
    (["tools/check_repo.py"], [verdict("MERGE high", 1, second=True, commit=OLD), verdict("MERGE normal", 2)], "the second one of the newest"),
    (["open_map/counts.csv"], [verdict("HOLD high", 1, commit=OLD), SECOND], "the first review says HOLD"),
    (["open_map/counts.csv"], [verdict("YOUR DECISION high", 1), SECOND], "the first review says YOUR DECISION"),
    (["open_map/counts.csv"], [FIRST, verdict("YOUR DECISION high", 2, second=True)], "the second review says YOUR DECISION"),
    (["tools/check_repo.py"], [verdict("HOLD normal", 1, second=True, commit=OLD), verdict("MERGE normal", 2)], "the second review says HOLD"),
    (["docs/log.md"], [verdict("HOLD low", 1)], "the first review says HOLD"),
])
def test_what_the_reviews_do_not_recommend_stays_open(files, comments, reason):
    why = missing(**changed(*files) | {"comments": comments})
    assert len(why) == 1 and reason in why[0]


@pytest.mark.parametrize("name", ["REVIEW.md", "CLAUDE.md", ".claude/agents/reviewer.md", ".github/workflows/check.yml", "tools/auto_merge.py"])
def test_nobody_but_jaksy9_merges_the_merge_rules(name):
    for comments in ([VERDICT], [FIRST, SECOND]):
        why = missing(**changed("docs/log.md", name) | {"comments": comments})
        assert len(why) == 1 and "only jaksy9 merges that" in why[0] and repr(name) in why[0]


def test_main_has_changed_since():
    code, text = {"filename": "tools/check_repo.py", "status": "modified"}, {"filename": "docs/log.md", "status": "modified"}
    normal, high = {"comments": [verdict("MERGE normal", 1)]}, changed("open_map/counts.csv") | {"comments": [FIRST, SECOND]}
    for good in (GOOD | normal, high):
        assert missing(**good | {"on_main": [text]}) == []
        assert "main has changed since, such as 'tools/check_repo.py'" in missing(**good | {"on_main": [text, code]})[0]
        assert "main has changed since" in missing(**good | {"on_main": [text] * 300})[0]       # there can be more than GitHub lists
    old = verdict("MERGE normal", 1), verdict("MERGE low", 2, second=True)
    assert "main has changed since" in missing(**GOOD | {"comments": old, "on_main": [code]})[0]
    for low in ([VERDICT], [VERDICT, verdict("MERGE low", 1, second=True)]):                    # low risk: texts only
        assert missing(**GOOD | {"comments": low, "on_main": [text, code] * 150}) == []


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
    [VERDICT, says("Fixed.")],
    [says("MERGE (low risk), round 1")],
    [says("MERGE (low risk), round 1, commit 5848087, but read point 2")],
    [says("MERGE (low risk), round 4, commit 5848087")],
    [says("MERGE (low risk), round 1, commit 584808")],
    [says("MERGE, second review, round 1, commit 5848087")],
    [says("Not MERGE (low risk), round 1, commit 5848087")],
    [says("> MERGE (low risk), round 1, commit 5848087")],
])
def test_verdict_missing(comments):
    why = missing(**GOOD | {"comments": comments})
    assert len(why) == 1 and "newest comment" in why[0]


@pytest.mark.parametrize("line", ["HOLD (high risk)", "HOLD (high risk), round 1, at 5848087", "## HOLD", "**YOUR DECISION** (high risk): which year?",
                                  "Hold (high risk)", "Verdict: HOLD", "Round 2: _HOLD_", "1. HOLD", "Your decision"])
@pytest.mark.parametrize("second", [", second review", " (Second Review)", ", second-review"])
def test_a_no_counts_in_any_form(line, second):
    old = verdict("MERGE high", 0), verdict("MERGE high", 1, second=True)
    table = changed("open_map/counts.csv")
    no, no2 = says(line, when="2026-12-28T13:02:00Z"), says(line + second, when="2026-12-28T13:02:00Z")
    for comments, who in (([*old, no], "first"), ([*old, no, verdict("MERGE high", 3, second=True)], "first"),
                          ([*old, no2], "second"), ([*old, no2, verdict("MERGE high", 3)], "second")):
        why = missing(**table | {"comments": comments})
        assert len(why) == 1 and why[0].startswith(f"the {who} review says ")
    assert missing(**table | {"comments": [*old, no, verdict("MERGE high", 3)]}) == []            # until the same review says yes


def test_the_word_hold_inside_a_sentence_is_no_verdict():
    for line in ("All rules hold.", "Holding on to the old numbers", "An answer to the HOLD of round 1"):
        assert missing(**changed("open_map/counts.csv") | {"comments": [says(line, when=BEFORE), FIRST, SECOND]}) == []
        assert auto_merge.verdict(says(line)) is None


def test_github_has_not_yet_worked_out_whether_it_conflicts():
    assert missing(**GOOD | {"pr": GOOD["pr"] | {"mergeable": None}}) == []


def test_the_newest_verdict_counts():
    hold = says("HOLD (low risk), round 2, commit 5848087")         # one hour after VERDICT
    assert missing(**GOOD | {"comments": [hold, VERDICT]}) == ["the first review says HOLD"]        # the order of the list does not matter
    assert missing(**GOOD | {"comments": [says(VERDICT["body"], when="2026-12-28T14:00:00Z"), hold]}) == []


def run(monkeypatch, on_github="true", refused=None, **other):
    """Lets the program run with invented answers of GitHub. Returns its result and the merges it asked for.
    Number 6 is always a pull request that has to stay open, 7 meets all conditions unless the test changes that.
    refused: GitHub refuses the merge of 7, and this is what it shows a few seconds later, not at once."""
    lists = {"pulls": [{"number": 6}, {"number": 7}], f"commits/{SHA}/check-runs": GOOD["checks"], f"compare/{SHA}...main": [],
             "pulls/8/files": GOOD["files"], "issues/8/comments": GOOD["comments"], "pulls/8/reviews": [], "pulls/8/comments": [],
             "pulls/6/files": GOOD["files"], "issues/6/comments": [], "pulls/6/reviews": [], "pulls/6/comments": [],
             "pulls/7/files": GOOD["files"], "issues/7/comments": GOOD["comments"], "pulls/7/reviews": [], "pulls/7/comments": []} | other
    merges = []

    def api(path, *more):
        if more:
            merges.append((path, *more))
            if refused and path == "pulls/7/merge":
                raise subprocess.CalledProcessError(1, "gh")
            return {"merged": True}
        if path.startswith("compare/"):
            return {"files": lists[path]}
        if path in ("pulls/6", "pulls/7", "pulls/8"):
            if lists[path + "/files"] is None:
                raise subprocess.CalledProcessError(1, "gh")
            return GOOD["pr"] | {"changed_files": len(lists[path + "/files"])}
        page = int(re.search(r"per_page=100&page=(\d+)$", path)[1])
        part = lists[path.split("?")[0]][100 * page - 100:100 * page]
        return {"check_runs": part} if "check-runs" in path else part

    monkeypatch.setattr(auto_merge, "api", api)
    monkeypatch.setattr(auto_merge.time, "sleep", lambda seconds: lists.update(refused) if seconds >= 5 else None)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    if on_github is not None:
        monkeypatch.setenv("GITHUB_ACTIONS", on_github)
    return auto_merge.main(), merges


MERGE_CALL = ("pulls/7/merge", "-X", "PUT", "-f", "merge_method=merge", "-f", f"sha={SHA}")


def test_merges_once_and_only_the_checked_commit(monkeypatch, capsys):
    assert run(monkeypatch) == (True, [MERGE_CALL])
    assert re.fullmatch(r"#6 stays open: .+\n#7 merged at \w+\n", capsys.readouterr().out)


def test_a_refused_merge_is_a_fault_only_if_all_conditions_are_still_met(monkeypatch, capsys):
    assert run(monkeypatch, refused={"pulls": []}) == (False, [MERGE_CALL])        # nothing changes
    assert "#7 meets all conditions, but GitHub refused" in capsys.readouterr().out
    running = GOOD["checks"] + [{"name": "check", "app": {"slug": "github-actions"}, "conclusion": None}]
    assert run(monkeypatch, refused={f"commits/{SHA}/check-runs": running}) == (True, [MERGE_CALL])
    assert "#7 stays open, GitHub refused the merge: the check is not green" in capsys.readouterr().out


def test_goes_on_if_github_does_not_answer_for_one(monkeypatch, capsys):
    assert run(monkeypatch, **{"pulls/6/files": None}) == (False, [MERGE_CALL])
    assert re.match(r"#6 stays open: GitHub did not answer.+\n#7 merged", capsys.readouterr().out)


def test_the_run_turns_red_if_something_went_wrong(monkeypatch):
    def gh(command, **options):
        if "pulls?" not in command[2]:
            raise subprocess.CalledProcessError(1, "gh")
        return subprocess.CompletedProcess(command, 0, stdout=pulls)

    monkeypatch.setattr(subprocess, "run", gh)
    for pulls, red in (("[]", False), ('[{"number": 7}]', True)):
        with pytest.raises(SystemExit) as end:
            runpy.run_path(str(ROOT / "tools" / "auto_merge.py"), run_name="__main__")
        assert end.value.code == red


def test_only_python_itself_is_loaded(tmp_path):
    """The workflow starts the program with -I. Without it, a new file tools/json.py would run with the right to write to main."""
    (tmp_path / "json.py").write_text("raise SystemExit('taken over')")
    (tmp_path / "auto_merge.py").write_text((ROOT / "tools" / "auto_merge.py").read_text(encoding="utf-8").replace("sys.exit(", "print("))
    for option, taken in (([], True), (["-I"], False)):
        out = subprocess.run([sys.executable, *option, str(tmp_path / "auto_merge.py")], capture_output=True, text=True, env={"PATH": ""}).stderr
        assert ("taken over" in out) == taken


def test_goes_on_after_a_refused_merge(monkeypatch, capsys):
    three = {"pulls": [{"number": 6}, {"number": 7}, {"number": 8}]}
    assert run(monkeypatch, refused={"pulls": []}, **three) == (False, [MERGE_CALL, ("pulls/8/merge", *MERGE_CALL[1:])])
    assert "#8 merged at" in capsys.readouterr().out


def test_goes_on_if_github_does_not_answer_after_a_refused_merge(monkeypatch, capsys):
    three = {"pulls": [{"number": 6}, {"number": 7}, {"number": 8}]}
    assert run(monkeypatch, refused={"pulls/7/files": None}, **three) == (False, [MERGE_CALL, ("pulls/8/merge", *MERGE_CALL[1:])])
    assert re.search(r"#7 stays open: GitHub did not answer.+\n#8 merged", capsys.readouterr().out)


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
    {"issues/7/comments": [FIRST, SECOND], f"compare/{SHA}...main": [GOOD["files"][0], {"filename": "README.md", "status": "modified"}]},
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
    assert [line for line in lines if auto_merge.VERDICT.fullmatch(line)] == [
        "MERGE (low risk), round 1, commit 5848087", "MERGE (high risk), second review, round 1, commit 5848087"]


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
      - run: python3 -I tools/auto_merge.py
        env:
          GH_TOKEN: ${{ github.token }}""".splitlines()


def test_ready_starts_the_check_and_the_check_starts_the_merge():
    """GitHub blocks pull_request_target in public repositories, so "ready for review" has to go through the check."""
    check = (ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8")
    assert check.startswith("name: check\n") and re.search(r"  pull_request:\n    types: \[.*\bready_for_review\b.*\]", check)
    for file in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "pull_request_target" not in file.read_text(encoding="utf-8")
