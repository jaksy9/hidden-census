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
- An old mistake that the pull request did not make goes to "Ideas" in ROADMAP.md. It does not stop the merge.

## Risk
- **Low:** texts, comments, new tests beside the old ones.
- **Normal:** code, new scripts, new pictures, changed tests, `README.md` and `AGENTS.md` (others rely on them).
- **High:** numbers in `open_map/`, the rule of the map, a new source, licences, deleted files, `CLAUDE.md`, `REVIEW.md`, `.claude/`, `.github/`, `tools/auto_merge.py`, `docs/release.md`, a new or changed task in `ROADMAP.md` (a finished task that moves to "Done" and a new idea are low).

The change decides about the risk, not its author. One file of a higher level lifts the whole pull request.

## Rounds
At most three. Round one reads everything. Rounds two and three only look at what changed since, and whether the findings are fixed. No new minor points after round one.

## Verdict
The first line of the review has exactly this form, with the verdict, the risk, the round and the newest commit that you read. Nothing else stands in it:

    MERGE (low risk), round 1, commit 5848087

- `MERGE`: no Important finding is open.
- `HOLD`: something Important is open, or could not be checked.
- `YOUR DECISION`: the work is right, but jaksy9 has to choose something. Say what, and what you recommend.

Then at most ten lines: what changes for users of the map, what was checked and how, what could not be checked, what is still open.

## Low risk merges itself
GitHub merges a pull request without jaksy9 if **all** of this is true (`tools/auto_merge.py`, always as it stands on `main`):
- it is not a draft, goes into `main` and has no conflict with it
- jaksy9 opened it, from a branch in this repository
- it adds or changes only files in `docs/`, except `docs/release.md`, and `ROADMAP.md`. A deleted or moved file is high risk
- the check `check` is green on the newest commit
- the newest comment that Claude wrote under the account jaksy9 is the verdict `MERGE (low risk)` for the newest commit
- jaksy9 wrote no comment in person. GitHub marks what Claude writes, so the program can tell

So on such a pull request the verdict is the last look. If you doubt the risk, take the higher one.

If something is missing, nothing happens and jaksy9 merges by hand. **To stop it:** jaksy9 writes any comment before the merge, also before the verdict. From then on only jaksy9 merges this pull request. **To undo it:** press "Revert" in the pull request, each is one commit. GitHub then opens a second pull request that jaksy9 merges.
