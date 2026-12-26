# Charmaine's Cakes

Read [docs/INTENT.md](docs/INTENT.md) before changing how anything looks, moves or reads. Judge the result against it before showing it, and update it when a new request changes the direction.

## Changing code

- [docs/SPEC.md](docs/SPEC.md) says what must hold. A fault is first written as a check that fails, then repaired.
- Do not change a check to make it pass. If a check and the spec disagree, stop and ask Douglas. If the check itself was wrong, the commit says so and why.
- `npm test` must pass before a change is called done, and `npm run test:faults` when a check changed. Give the command and its result with the claim.
- Someone who did not write the change reads it against the spec, without editing.
