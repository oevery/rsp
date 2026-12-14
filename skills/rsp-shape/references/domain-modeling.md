# Domain modeling (Shape design method)

Use this procedure only for a question about domain language, identity, lifecycle, invariants, relationships, or ownership.

Use authoritative context, Specs, code, tests and user language to resolve:

- Existing terms and contradictions; do not silently choose a conflicting source.
- Identity, owners, allowed transitions, invariants and relationships. Distinguish domain concepts from transport, storage, UI and helper representations.
- Observable lifecycle scenarios across creation, transitions, failure, cancellation, deletion and relevant scope boundaries, not type names alone.

Propose the smallest coherent model explaining the evidence. Check relevant boundary cases and materially distinct production uses. For a new concept without consumers, use intended scenarios and acceptance conditions, not claims of observed behavior. If evidence for an expected consumer is missing, identify the gap and limit conclusions that depend on it. Separate evidence-forced conclusions from choices needing owner confirmation.

Return canonical terms, definitions, ownership and lifecycle implications, conflicts with current usage, alternatives, and unresolved owner decisions. Planned vocabulary may update only the authorized selected Change `Design`; flag possible current-fact or rationale destinations without writing them.
