# AAAIM-PathwayAnnotator

An optional GUI extension for AAAIM, under development. **AAAIM provides all annotation computation.** The extension adapts PathwayAnnotator’s graphical model presentation and curation workflow so users can inspect recommendations and evidence, accept or reject candidates, and edit annotations before exporting a reviewed biological model. Standalone AAAIM remains usable independently of the GUI.

The active project scope is GUI integration. Competitive benchmarking and hybrid annotation development were superseded by [D013](docs/DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration).

## Saved-output review prototype

The Phase 3 prototype reviews synthetic saved AAAIM interchange results. It does not run annotation inference or export SBML.

Prerequisites: Python 3.12, Rust with the `wasm32-unknown-unknown` target, and Trunk.

```text
py -3.12 -m pip install pytest
cd frontend
trunk build --release
cd ..
py -3.12 -m companion.bridge
```

Open `http://127.0.0.1:8765/`. The bridge is loopback-only and serves the existing synthetic fixtures.

- [Roadmap v1.6](docs/ROADMAP.md)
- [Project status and historical evidence](docs/PROJECT_STATUS.md)
- [Decision log](docs/DECISIONS.md)
- [Development workflow](docs/WORKFLOW.md)
- [Interchange contract](docs/interchange_contract.md)
- [Phase 3 report](docs/reports/phase_3_report.md)
- [Phase 3 revision report](docs/reports/phase_3_revision_report.md)
