"""Merges the pull requests that the reviews recommend. The conditions are explained in REVIEW.md.

GitHub runs this file as it stands on main (.github/workflows/auto-merge.yml), so a pull request cannot change
the rules for itself. It only asks GitHub about the pull requests and never opens their files.

    python tools/auto_merge.py     # anywhere else: says what it would do and merges nothing
"""
import json
import os
import re
import subprocess
import sys
import time

REPO, OWNER = "jaksy9/hidden-census", "jaksy9"
VERDICT = re.compile(r"(?P<word>MERGE|HOLD|YOUR DECISION) \((?P<risk>low|normal|high) risk\)(?P<second>, second review)?, "
                     r"round [1-3], commit (?P<commit>[0-9a-f]{7,40})")
# A no counts without the exact form too, if the line begins with it: "Hold (high risk)", "## Verdict: HOLD", "1. HOLD".
STOP = re.compile(r"[\W\d]*(?:[\w -]{1,40}:\W*)?(HOLD|YOUR DECISION)\b.*", re.IGNORECASE)
RISKS = ["low", "normal", "high", "jaksy9"]      # jaksy9: nobody else merges it, whatever the reviews say
MERGE_RULES = {"review.md", "tools/auto_merge.py", "tests/test_auto_merge.py"}
HIGH = {"agents.md", "docs/release.md", "data_licences.md", "license", "hidden_census/openmap.py", ".mcp.json"}


def least_risk(file: dict) -> str:
    """The lowest risk that a changed file can have. The reviewers may say more, never less."""
    name = file["filename"].lower()
    for n in (name, file.get("previous_filename", "").lower()):       # a moved file has two names
        if n in MERGE_RULES or n.startswith((".github/", ".claude/")) or "/.claude/" in n or n.split("/")[-1] in ("claude.md", "claude.local.md"):
            return "jaksy9"
    table = name.startswith("open_map/") and not name.endswith((".md", ".py"))
    if table or name in HIGH or file["status"] not in ("added", "modified"):
        return "high"
    return "low" if name == "roadmap.md" or name.startswith("docs/") else "normal"


def verdict(comment: dict) -> dict | None:
    """The verdict in the first line of a comment, or None."""
    line = re.sub(r"[`*_]", "", comment["body"].strip().splitlines()[0]).strip()
    if said := VERDICT.fullmatch(line):
        return said.groupdict()
    said = STOP.fullmatch(line)
    return said and {"word": said[1], "risk": "low", "second": bool(re.search(r"second\W+review", line, re.IGNORECASE)), "commit": ""}


def missing(pr: dict, files: list, checks: list, comments: list, on_main: list) -> list[str]:
    """The conditions that are not met. Only a pull request without any is merged.
    on_main: the files that changed on main since the branch took it in."""
    out = []
    if pr["state"] != "open":
        out.append("it is closed")
    if pr["draft"]:
        out.append("it is a draft")
    if pr["base"]["ref"] != "main":
        out.append("it does not go into main")
    if (pr["head"]["repo"] or {}).get("full_name") != REPO:
        out.append("its branch is not in this repository")
    if pr["user"]["login"] != OWNER:
        out.append(f"it was not opened by {OWNER}")
    if pr["mergeable"] is False:
        out.append("it conflicts with main")

    if not files or len(files) != pr["changed_files"]:
        out.append("the list of its files is empty or not complete")
    floor = max((least_risk(f) for f in files), key=RISKS.index, default="low")
    named = next((f["filename"] for f in files if least_risk(f) == floor), "")
    if floor == "jaksy9":
        out.append(f"it changes the rules for merging and reviewing, such as {named!r}, and only {OWNER} merges that")

    runs = [c for c in checks if c["name"] == "check" and c["app"]["slug"] == "github-actions"]
    if not runs or any(c["conclusion"] != "success" for c in runs):
        out.append("the check is not green on the newest commit")

    # Claude writes under the account of jaksy9 too, and GitHub marks these comments with the app "claude". Reviews and
    # line comments have no such mark, so they never count as Claude's. Whatever jaksy9 writes in person stops the merge.
    said = [c for c in comments if (c["user"] or {}).get("login") == OWNER and (c["body"] or "").strip()]
    by_claude = [c for c in said if (c.get("performed_via_github_app") or {}).get("slug") == "claude"]
    if len(by_claude) < len(said):
        out.append(f"{OWNER} commented in person and decides")

    # The commit in the verdict proves that it was written after that commit. Dates do not: a commit can be made early
    # and pushed late.
    verdicts = [verdict(c) for c in sorted(by_claude, key=lambda c: c["created_at"])]
    if not verdicts or not verdicts[-1]:
        return out + ["the newest comment by Claude does not begin with a verdict, such as 'MERGE (low risk), round N, commit SHA'"]
    newest = verdicts[-1]
    first, second = ([v for v in verdicts if v and bool(v["second"]) == is_second][-1:] for is_second in (False, True))
    if not pr["head"]["sha"].startswith(newest["commit"]):
        out.append("the newest verdict is about an older commit")
    no = [f"the {'second' if v['second'] else 'first'} review says {v['word']}" for v in first + second if v["word"] != "MERGE"]
    if no:
        return out + no
    if RISKS.index(newest["risk"]) < RISKS.index(floor) < RISKS.index("jaksy9"):
        out.append(f"the newest verdict says {newest['risk']} risk, but {named!r} is at least {floor} risk")
    # The first review may be about an older commit: after a finding of the second review, only that one looks again.
    risks = [v["risk"] for v in first + second]
    if "high" in risks and not (risks == ["high", "high"] and pr["head"]["sha"].startswith(second[0]["commit"])):
        out.append("high risk needs a first and a second review that both say so, the second one of the newest commit")
    # The reviews and the check know only the main that the branch took in. Texts in docs/ and the roadmap do not matter.
    moved = [f["filename"] for f in on_main if least_risk(f) != "low"]
    if set(risks) != {"low"} and (moved or len(on_main) >= 300):       # GitHub lists 300 files at most
        out.append(f"main has changed since, such as {(moved or ['many files'])[0]!r}. Take it in and let the last reviewer look at that")
    return out


def api(path: str, *more: str):
    return json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/{path}", *more], stdout=subprocess.PIPE, text=True, check=True).stdout)


def pages(path: str, key: str = "") -> list:
    out, n = [], 1
    while True:
        part = api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
        part = part[key] if key else part
        out += part
        if len(part) < 100:
            return out
        n += 1


def look(n: int) -> tuple[str, list[str]]:
    """The newest commit of a pull request and the conditions that it does not meet."""
    pr = api(f"pulls/{n}")
    head = pr["head"]["sha"]
    return head, missing(pr, pages(f"pulls/{n}/files"), pages(f"commits/{head}/check-runs", "check_runs"),
                         pages(f"issues/{n}/comments") + pages(f"pulls/{n}/reviews") + pages(f"pulls/{n}/comments"),
                         api(f"compare/{head}...main")["files"])


def merge(n: int, on_github: bool) -> bool:
    """Merges one pull request if all conditions are met. False if GitHub refused it although they still are."""
    head, why = look(n)
    if why:
        print(f"#{n} stays open: {'; '.join(why)}")
    elif not on_github:
        print(f"#{n} would be merged at {head}")
    else:
        try:
            # Not "squash": GitHub would name jaksy9, who opened the pull request, as the author of that commit.
            api(f"pulls/{n}/merge", "-X", "PUT", "-f", "merge_method=merge", "-f", f"sha={head}")
            print(f"#{n} merged at {head}")
        except subprocess.CalledProcessError:
            # "Ready for review" starts the check again. In the first seconds GitHub already refuses the merge, but the
            # old check still looks green. That is no fault: the end of the check starts the next run.
            time.sleep(10)
            why = look(n)[1]
            if not why:
                print(f"#{n} meets all conditions, but GitHub refused the merge. The reason stands above.")
                return False
            print(f"#{n} stays open, GitHub refused the merge: {'; '.join(why)}")
    return True


def main() -> bool:
    """Looks at every open pull request. False if something went wrong with one of them."""
    on_github, fine = os.environ.get("GITHUB_ACTIONS") == "true", True
    for n in [p["number"] for p in pages("pulls?state=open")]:
        try:
            fine = merge(n, on_github) and fine
        except subprocess.CalledProcessError:
            print(f"#{n} stays open: GitHub did not answer. The reason stands above.")
            fine = False
    return fine


if __name__ == "__main__":
    sys.exit(not main())
