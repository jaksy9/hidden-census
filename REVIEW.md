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
- **Low:** texts, comments, more tests.
- **Normal:** code, new scripts, new pictures.
- **High:** numbers in `open_map/`, the rule of the map, a new source, licences, deleted files, `CLAUDE.md`, `REVIEW.md`, `.claude/`, `.github/`.

The change decides about the risk, not its author. One file of a higher level lifts the whole pull request.

## Rounds
At most three. Round one reads everything. Rounds two and three only look at what changed since, and whether the findings are fixed. No new minor points after round one.

## Verdict
The first line of the review, exactly one of these, with the risk:
- `MERGE (low risk)`: no Important finding is open.
- `HOLD`: something Important is open, or could not be checked.
- `YOUR DECISION`: the work is right, but jaksy9 has to choose something. Say what, and what you recommend.

Then at most ten lines: what changes for users of the map, what was checked and how, what could not be checked, what is still open.
