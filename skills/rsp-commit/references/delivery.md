# Exact local delivery

Use only after Commit's pre-staging audit passes with explicit local authority. Respect nearer required methods and denials. An incompatible requirement needs an owner decision, not a trial commit, wrapper or fallback.

Observe required audits and preparation separately by default. In a batch, explicitly gate each `git add` or `git commit` on every prerequisite succeeding. Shell newlines and final exit status are insufficient. Failed or unavailable prerequisites block dependent writes. Inspect actual index and worktree effects before permitted recovery; later success cannot erase a premature write.

## Bind the final index and message

1. Stage only authorized content with exact path handling. Recheck operation state through `git rev-parse --git-path` as in the audit. Inspect status, all cached paths and the complete diff, including sensitive material. Use NUL-delimited path observations before and after delivery, not whitespace splitting or display quoting. Stop on any boundary mismatch without repairing unrelated staging.
2. Match the final index to the audited evidence. If staging changed the boundary, reassess applicability and fill missing or invalidated coverage; unchanged applicable results need no rerun.
3. Read HEAD with `git --no-replace-objects rev-parse --verify 'HEAD^{commit}'`. On failure, accept unborn only if `git symbolic-ref -q HEAD` names `refs/heads/...` and `git show-ref --verify --quiet <that-ref>` confirms absence (exit 1). Other errors stop. Record that state and `git write-tree` transiently to bind ancestry, content, modes and deletions. Never replace a caller-fixed snapshot.
4. Derive a concise subject from the final cached diff. Follow project rules and checks, including established Conventional form. Load [message and references](message.md) for tracked, integration, Group, release, issue-related or non-trivial messages. Omit a body only when permitted and the subject suffices. Keep material rationale, behavior changes, removals, migration constraints, risks and omissions, not session history, file inventories or routine check output. A supplied message must match the boundary; respect any prohibition on editing it.
5. Prepare actual multiline text outside the worktree where possible or at an explicitly allowed path. Never include the temporary message file in delivery. Literal backslash-n is not newline transport; legitimate escape notation in prose must not be decoded or rejected.

## Attempt once and inspect actual effects

1. Immediately before execution compare HEAD (including unborn state) and `git write-tree` with the reviewed snapshot. Drift stops without index repair. These sequential observations are not a cross-process lock.
2. Attempt `git commit --cleanup=verbatim -F <message-file>` exactly once with the safely prepared, quoted path. Preserve normal hooks and signing policy.
3. Read resulting HEAD. Inspect that immutable SHA with `git --no-replace-objects cat-file commit <sha>` for raw message, tree and parents and `git --no-replace-objects diff-tree --root --no-commit-id --name-only --no-renames -r -z <sha>` for actual paths.
4. Require the reviewed tree and paths, one parent equal to reviewed HEAD (none for unborn) and the complete prepared message with at most one terminal LF difference. Recheck final HEAD still identifies that SHA. Compare remaining staged, unstaged and untracked work with the prior boundary. Inspect hook effects and report invalidated evidence, not routine product reruns.

Exit zero alone is insufficient. After any failure observe HEAD and actual index and worktree effects before distinguishing pre-execution refusal, Git failure with unchanged HEAD, created-commit mismatch or incomplete observation. Unchanged HEAD does not rule out hook effects. Stop on mismatch or uncertainty; never retry, amend, reset, roll back, repair or claim success with missing or conflicting observations.
