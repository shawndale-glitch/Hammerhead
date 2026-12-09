# QA rules - the method in five lines

1. **The process model is the source of truth.** Test cases come from the released workflow (`inputs/<process>/workflow.yaml`) and its scenarios, never from what the application happens to do.
2. **Every case names what it covers:** a scenario path or a node ID from the model. A case that covers nothing is cut.
3. **Test data is synthetic.** No real people, suppliers, guests, addresses, emails, phone numbers or account numbers, ever. The scan in stage 03 enforces it; a fail stops the run.
4. **The agent drafts, people decide.** Scope is confirmed by the PM, cases by the SME, and go/no-go by the business owner. An agent never signs a check that names a person.
5. **A result is evidence, not opinion.** Results come only from running the cases against the release named in `run.yaml`. CI re-runs them; a result that can't be reproduced fails the build.
