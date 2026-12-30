# How a pull request is reviewed

The question is: **would the map, the program or a statement be wrong after the merge?** Everything else is minor.

## Important, must be fixed before the merge
- a number that is not in its source, a source that nobody opened, an invented link
- a private table, or something that reveals it, in the files, a picture, a test or the text of the pull request
- a source whose licence does not allow passing it on
- a setting that was chosen on the same count it is tested on, or misses that are left out
- code that gives a wrong result, breaks a command or tool that people use, or fails without a message
- a test that was removed or made weaker so that it passes
- "done" although the "Done when" of the task is not met

## Minor
At most three, in one line each. No remarks about style, names or things that `check` already tests.

## Evidence
- Every finding has a file and line, what is there, what should be there, and how you know it: a command with its output, or the page of the source. No guess from a name.
- If the same mistake can be in other places, look for all of them and name them in one finding.
- Look through all commits of the branch, not only the final difference: each of them enters the history of `main`, also a table that a later commit deleted.
- An old mistake that the pull request did not make goes to "Ideas" in ROADMAP.md. It does not stop the merge.

## Risk
- **Low:** only texts in `docs/` and `ROADMAP.md`.
- **Normal:** code, comments in it, scripts, pictures, tests, all other texts, also `README.md` (others rely on it).
- **High:** numbers in `open_map/`, the rule of the map, a new source, licences, deleted or moved files, `AGENTS.md` (every thread loads it), `CLAUDE.md`, `REVIEW.md`, `.claude/`, `.github/`, `.mcp.json`, `tools/auto_merge.py`, `docs/release.md`, a new or changed task in `ROADMAP.md` (a finished task that moves to "Done" and a new idea are low).

The change decides about the risk, not its author. One file of a higher level lifts the whole pull request.

## Rounds
At most three. Round one reads everything. Rounds two and three only look at what changed since, and whether the findings are fixed. No new minor points after round one. A look at nothing but a merge of `main`, or at a choice that jaksy9 made meanwhile, keeps the number of the last round.

## Second review
High risk needs two reviews. The first comes from the sub-agent `reviewer`, the second from a separate thread that reads everything itself before it opens the first one. After a finding of the second review, only the second one looks again.

Only a review in a separate thread writes `second review` into its first line. The thread that made the pull request and its sub-agents never do.

## Verdict
The first line of the review has exactly this form, with the verdict, the risk, the round and the newest commit that you read. Nothing else stands in it:

    MERGE (low risk), round 1, commit 5848087
    MERGE (high risk), second review, round 1, commit 5848087

- `MERGE`: no Important finding is open. **GitHub merges after the last one, nobody reads it again.**
- `HOLD`: something Important is open, or could not be checked.
- `YOUR DECISION`: the work is right, but it needs a choice that only jaksy9 can make: anything under "Stop and ask jaksy9" in [CLAUDE.md](CLAUDE.md), a new or changed task in `ROADMAP.md`, the open questions of a plan, and a new or changed rule about merging, reviewing or who decides, in whatever file it stands. Say what has to be chosen, and what you recommend.

Then at most ten lines: what changes for users of the map, what was checked and how, what could not be checked, what is still open.

**If jaksy9 has already made the choice** in the project, the description of the pull request links that message or card. It is then high risk, and the second review opens the link and compares. If it fits, the verdict is `MERGE`. The word of the thread alone is not enough. The first review cannot open the link: if nothing else is open, its verdict is `MERGE (high risk)`, and it says that the second one has to open the link. A review that ended with `YOUR DECISION` has to look again after the choice, also the first one.

## How a choice is put to jaksy9
In the project, in simple English, and not limited to ten lines:
1. what the issue is and what has to be decided
2. enough background to understand it without having followed the work
3. every choice with its advantages and disadvantages
4. the recommendation, and why

## What GitHub merges by itself
GitHub merges a pull request without jaksy9 if **all** of this is true (`tools/auto_merge.py`, always as it stands on `main`):
- it is not a draft, goes into `main` and has no conflict with it
- jaksy9 opened it, from a branch in this repository
- the check `check` is green on the newest commit
- the newest comment that Claude wrote under the account jaksy9 is a verdict for the newest commit, and neither review ended with `HOLD` or `YOUR DECISION`
- **low risk:** one `MERGE`, and only files in `docs/` and `ROADMAP.md` were added or changed
- **normal risk:** one `MERGE`. Since the branch took in `main`, nothing but such texts has changed there
- **high risk:** the same, but `MERGE (high risk)` from both reviews, the second one for the newest commit
- the verdict does not say less than the files demand. Files other than such texts are at least normal risk. Deleted or moved files, everything in `open_map/` except texts and scripts, `hidden_census/openmap.py`, the licences, `AGENTS.md`, `docs/release.md` and `.mcp.json` are high risk
- it does not change the rules for merging and reviewing: `.github/`, `REVIEW.md`, `tools/auto_merge.py` and its test, and `CLAUDE.md`, `CLAUDE.local.md` and `.claude/` in any folder. **Only jaksy9 merges these**
- jaksy9 wrote no comment in person. GitHub marks what Claude writes, so the program can tell

If something is missing, nothing happens, and the run of `auto-merge` names the reason. The merge commit bears the name github-actions[bot], the commits in it that of Claude.

**To stop it:** jaksy9 writes any comment before the merge, also before the verdict. From then on only jaksy9 merges this pull request. **To undo it:** press "Revert" in the pull request. GitHub then opens a second pull request that jaksy9 merges. To bring the work back later, start a new branch from `main` and revert the revert first. Otherwise only the changes made after it arrive.

**What the program cannot prove:** that a review really took place, and that the second one comes from another thread. Everything that Claude writes has the same account and the same mark. A thread that breaks these rules, or follows an instruction hidden in a web page, could write both verdicts itself. And where only the content shows the risk, not the name of the file, the program takes the reviewer's word: a new task in `ROADMAP.md` with one `MERGE (low risk)` would be merged.
