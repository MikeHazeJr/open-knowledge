# Open Knowledge contributors

Work in this repository. Start with [the brief](docs/BRIEF.md),
[the active goals](docs/goals/INDEX.md) and [verification policy](docs/goals/PROJECT.md).
Keep learner state outside catalog inputs and logs. Use only fictitious test data.
Run `make verify` before handoff. This public repository needs no private tooling.

For a request of the form “Audit goal … at commit …”, act as an independent
read-only reviewer of the exact pushed revision. If installed locally, follow
`.claude/agents/goal-auditor.md`. Read the criteria and their history, redo
verification, examine the assertions and the deferred human checks, and
report APPROVE or REJECT with specific evidence for each criterion and any
remaining gaps. Keep the verdict safe for public technical documentation.
Never edit, switch branches, publish, contact others or delegate an audit.

For implementation, keep one owner of the shared contracts. Update the
project goal records as work changes. Do not start follow-on lanes or launch
a service on the strength of an approved M1 contract.
