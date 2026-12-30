# Synthetic Phase 2 fixtures

All files in this directory are **synthetic**. They were constructed for the
interchange-contract tests. They are not AAAIM inference outputs, not
PathwayAnnotator pack data, and not protected benchmark or case-study results.

| File | Role |
| --- | --- |
| `synthetic_phase2_model.xml` | Small SBML Level 3 model used as the biological source sketch. |
| `synthetic_phase2_model_snapshot.json` | Companion projection of element SIds, names, compartments, participants and existing annotations. The adapter reads this snapshot; it does not parse SBML. |
| `synthetic_phase2_species.csv` | AAAIM-shaped species recommendation rows using pinned public column names. |
| `synthetic_phase2_reactions.csv` | AAAIM-shaped grounded reaction rows. |
| `synthetic_phase2_reaction_evidence.jsonl` | Display-ready retrieval evidence. Provider request payloads are omitted. |
| `synthetic_phase2_review_contract.json` | Contract-level review-decision examples, including a stale-revision case. |

Identifiers such as `SYNTH:` namespaces, placeholder accessions and invented
labels are deliberate synthetic markers.
