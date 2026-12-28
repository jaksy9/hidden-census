"""Merges the pull requests of low risk, one commit each. The conditions are explained in REVIEW.md.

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
LOW_RISK = re.compile(r"MERGE \(low risk\), round [1-3], commit ([0-9a-f]{7,40})")


def may_merge_itself(name: str) -> bool:
    return name == "ROADMAP.md" or name.startswith("docs/") and name != "docs/release.md"


def missing(pr: dict, files: list, checks: list, comments: list) -> list[str]:
    """The conditions that are not met. Only a pull request without any is merged."""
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
    other = [f["filename"] for f in files if not may_merge_itself(f["filename"])]
    if other:
        out.append(f"files that need jaksy9: {len(other)}, such as {other[0]!r}")
    gone = [f["filename"] for f in files if f["status"] not in ("added", "modified")]   # a moved file counts as deleted
    if gone:
        out.append(f"deleted or moved files: {len(gone)}, such as {gone[0]!r}")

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
    newest = max(by_claude, key=lambda c: c["created_at"], default={"body": "-"})
    low = LOW_RISK.fullmatch(re.sub(r"[`*]", "", newest["body"].strip().splitlines()[0]).strip())
    if not low:
        out.append("the newest comment by Claude does not begin with 'MERGE (low risk), round N, commit SHA'")
    elif not pr["head"]["sha"].startswith(low[1]):
        out.append("the newest verdict is about an older commit")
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
                         pages(f"issues/{n}/comments") + pages(f"pulls/{n}/reviews") + pages(f"pulls/{n}/comments"))


def main() -> bool:
    """Looks at every open pull request. False if GitHub refused a merge although all conditions are met."""
    on_github, fine = os.environ.get("GITHUB_ACTIONS") == "true", True
    for n in [p["number"] for p in pages("pulls?state=open")]:
        head, why = look(n)
        if why:
            print(f"#{n} stays open: {'; '.join(why)}")
        elif not on_github:
            print(f"#{n} would be merged at {head}")
        else:
            try:
                api(f"pulls/{n}/merge", "-X", "PUT", "-f", "merge_method=squash", "-f", f"sha={head}")
                print(f"#{n} merged at {head}")
            except subprocess.CalledProcessError:
                # "Ready for review" starts the check again. In the first seconds GitHub already refuses the merge, but the
                # old check still looks green. That is no fault: the end of the check starts the next run.
                time.sleep(10)
                why = look(n)[1]
                if why:
                    print(f"#{n} stays open, GitHub refused the merge: {'; '.join(why)}")
                else:
                    print(f"#{n} meets all conditions, but GitHub refused the merge. The reason stands above.")
                    fine = False
    return fine


if __name__ == "__main__":
    sys.exit(not main())
