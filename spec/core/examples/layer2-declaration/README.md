# Layer 2 declaration vectors

`valid-basic.json` is a valid candidate. The following documents MUST be rejected:

- `invalid-candidate-skill.json`: schema rejects non-production skill label.
- `invalid-unknown-field.json`: schema rejects an unknown executable field.
- `invalid-prompt-digest.json`: semantic validation detects a digest that does not cover prompt content.
