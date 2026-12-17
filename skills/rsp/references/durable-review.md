# Durable writeback decision

Use for necessary stable-knowledge updates or terminal delivery and closure preparation. Passing checks, resuming work or refreshing only Tasks and Verify with otherwise accurate records does not trigger writeback.

## Establish the evidence boundary

Inspect applicable implementation evidence, authoritative contracts and the selected Change when tracked. Writeback replaces neither verification nor required Review. For routine updates, write only justified facts or rationale, reconcile affected sections and check those edits. Preserve ongoing plans and unfinished work. Only terminal delivery or closure preparation/audit requires [whole-Change convergence](convergence.md); use its sequence before writing.

Use `rsp ready <work-ref> --json` only for needed readiness or target advice. `durableReview.factCandidateTargets`, `decisionRecordsPath` and Spec delta markers guide selection, never authorize edits or automatic promotion. Obtain fresh readiness immediately before authorized archive, not twice for different roles.

When a diagnostic tool fails, inspect its cause and effects. Use another permitted read/search method for the same authoritative artifacts. Do not replace named required checks, infer readiness from manual reading or mutate protected RSP files to obtain a gate. Missing decisive migration, structural or verification evidence leaves dependent closeout incomplete.

If inspection reports only `RSP project requires an update` without update authority, do not run `rsp update`. Preserve supported implementation and verification outcomes; report affected knowledge, readiness or delivery gaps. Archive requires current readiness. Commit may assess a separately authorized checkpoint against its exact boundary and required evidence; it stops if that evidence is affected or unavailable. Other inspection failures and required checks remain unresolved.

Observe acceptance-critical commands separately by default. A batch must stop on failure and expose every result and exit status; trailing success proves no earlier pass. For a missing result, re-observe only that read-only or proven repeat-safe check by its declared method. Inspect effects before repeating mutations. Keep dependent lifecycle actions incomplete until required checks pass. Use existing document/link checks or known-path inspection instead of improvised general Markdown regex parsing. Ordinary reads may be batched.

## Decide current facts and lasting rationale

Correct stale contracts. Before adding a fact, ask what a future reader would decide differently, risk breaking or have to rediscover at significant cost. Omit replaceable details already clear from code or configuration. Assess lasting rationale separately. If neither facts nor rationale need an update, skip writeback.

Report actual updates, unresolved decisions and requested readiness (`yes | no`, evidence and blockers), including exact targets and reasons where needed. Omit routine no-op fields. Load the [full decision format](durable-decision.md) only on explicit request or for a technical consumer.

## Write current facts to their owner

For a changed stable fact, revise the affected rule in the smallest existing owner. Merge overlapping cases, preserve distinct outcomes and link other readers to that rule:

- `README` owns introduction, usage and starting points, not duplicate specifications.
- `AGENTS.md` owns scoped operating rules, authority and checks, not product behavior.
- Authorized root or local `CONTEXT.md` owns canonical vocabulary, domain relationships and navigation, not implementation notes or session history. Define a term once in its domain and link it elsewhere.
- Specs own current capabilities, collaboration contracts, boundaries and necessary constraints, not code inventories or future plans. Domain contracts use their relevant Spec; project-wide architecture uses `.rsp/specs/design.md`. Keep design references when they define normative evidence.
- Change owns this outcome's delta, design, work and evidence, not a full baseline copy. Decision Records own significant choices, alternatives and consequences, not another current-contract definition. Archives retain historical evidence, not current authority.

Create a Spec only for reusable truth with no suitable existing owner.

For substantial authorized writeback, use `rsp-doc` when available. A partial or older installation may instead apply these local checks; neither method replaces required Review:

- State what consumers can rely on across implementations. Keep exact values or mechanisms when the contract depends on them.
- New domain Specs may use Purpose, Boundaries, Contracts, Scenarios and Constraints as a scaffold. Domain headings and normative design references remain valid; neither table shape nor template conformity selects ownership.
- Include only useful discriminating scenarios; Given/When/Then is optional. Plain-prose hints may stay, but requirements and limits remain visible.
- Link rationale to its Decision Record and verification to the Change. Resolve Spec/code discrepancies before choosing the correction owner; code alone supplies no new promise.
- Check that the future reader can find and use grounded facts, understand conditions and unknowns, and follow valid references. Preserve meaning; do not rewrite existing Specs merely for matching headings.

## Write lasting rationale when needed

Create or update a Decision Record only for a hard-to-reverse or surprising choice with a real tradeoff. It owns rationale, alternatives, tradeoffs and consequences, not duplicated current facts. Choose one exact file under `durableReview.decisionRecordsPath`, not the directory itself.

Never use generated indexes, archives, or the managed RSP block as ordinary writeback targets. Keep narrative history, debugging notes, task chronology, and transient evidence out of Specs and Decisions.
