# Deep clarification

Read this reference only when the user explicitly asks for rigorous challenge, or normal shaping leaves a high-risk decision whose dependent choices remain unresolved.

## Establish the fact boundary

Ground each decision and its implementation consequence in available code, tests, instructions, Specs and Decision Records before asking.

## RSP design return

For an RSP-tracked domain or module design question, use Shape's conditional design method and return one bounded result containing:

- the unresolved design question;
- authoritative project inputs by path;
- the expected existing artifact or decision output;
- its permitted mutation boundary;
- the same returning WorkOwner reference.

Design analysis does not grant artifact mutation; existing project documents retain domain and architecture authority. Consume settled evidence in the same Shape request and continue against the same Change only when authorized.

## Traverse one decision at a time

Ask exactly one owner decision per turn. Include a recommended answer grounded in inspected facts and the material tradeoff it resolves. After each answer, continue only along that decision's dependencies and derive available facts from the repository.

When no material dependent decision remains, summarize the resulting behavior, boundaries, and acceptance contract, then ask the owner to confirm shared understanding. Keep all artifacts unchanged until that confirmation. After confirmation, write only authorized decisions into their existing RSP owners and reapply the Shape Ready gate.

Return to the same owner (`StopDisposition: return-to-shape`), not the prior execution path. Each material dependent decision needs confirmation or an explicit blocker. Only after confirmation and Shape Ready may Core derive a fresh route for the ready `WorkOwner`.
