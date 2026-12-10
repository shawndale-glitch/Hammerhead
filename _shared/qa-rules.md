# QA rules - the method in six lines

1. **The expected result comes from the requirement, never from the code.** Test cases come from the released process model (`inputs/<process>/workflow.yaml`) and its scenarios. A test written from the code would pass the code's own mistakes.
2. **Every case names what it covers:** a scenario path or a node ID from the model, and its criticality from `criticality-matrix.yaml`. A case that covers nothing is cut.
3. **Test data is synthetic.** No real people, suppliers, guests, addresses, emails, phone numbers or account numbers, ever. The scan in stage 03 enforces it; a fail stops the run.
4. **Nothing the agent drafts goes in without a person's approval.** The PM confirms the scope, the SME the cases, a person each failure's cause, and the business owner the go/no-go. An agent never signs a check that names a person.
5. **No failure reaches the business unclassified.** Each failure is a real defect, a broken script, a data problem or an environment problem. Only real defects become defects; the rest go back to the stage that can fix them.
6. **A result is evidence, not opinion.** Results come only from running the cases against the release named in `run.yaml`. CI re-runs them; a result that can't be reproduced fails the build.
