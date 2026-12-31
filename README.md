# AAAIM-PathwayAnnotator

An optional GUI extension for AAAIM, under development. **AAAIM provides all annotation computation.** The extension adapts PathwayAnnotator’s graphical model presentation and curation workflow so users can inspect recommendations and evidence, accept or reject candidates, and edit annotations before exporting a reviewed biological model. Standalone AAAIM remains usable independently of the GUI.

The active project scope is GUI integration. Competitive benchmarking and hybrid annotation development were superseded by [D013](docs/DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration).

## Local model review prototype

The bridge starts with synthetic saved AAAIM results. **Open model** loads a local SBML file into a read-only session for inspection. Engine results and review decisions from the previous model are discarded on a successful replacement.

Prerequisites are Python 3.12 with python-libsbml 5.20.5, Rust with the `wasm32-unknown-unknown` target, and Trunk.

```text
py -3.12 -m pip install python-libsbml==5.20.5
cd frontend
trunk build --release
cd ..
py -3.12 -m companion.bridge
```

Open `http://127.0.0.1:8765/`. Use **Open model** and select `fixtures/synthetic_phase4a_model.xml` to try import. Restart the bridge and reload the page to return to the saved-output fixture. Model import and review state are local and in memory.

- [Roadmap v1.7](docs/ROADMAP.md)
- [Project status and historical evidence](docs/PROJECT_STATUS.md)
- [Decision log](docs/DECISIONS.md)
- [Development workflow](docs/WORKFLOW.md)
- [Interchange contract](docs/interchange_contract.md)
- [Phase 3 report](docs/reports/phase_3_report.md)
- [Phase 3 revision report](docs/reports/phase_3_revision_report.md)
- [Phase 4A import and session report](docs/reports/phase_4a_report.md)
