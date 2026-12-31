# Frontend source attribution

This prototype reuses presentation source from PathwayAnnotator under the
upstream dual license `MIT OR Apache-2.0`.

- Original repository: https://github.com/sys-bio/PathwayAnnotator
- Pinned revision: `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`
- Copyright: Copyright (c) 2026 Herbert Sauro
- License texts: [LICENSE-MIT](LICENSE-MIT) and [LICENSE-APACHE](LICENSE-APACHE)

Reused or adapted source:

| Companion path | Upstream path | Adaptation |
| --- | --- | --- |
| `frontend/style.css` | `crates/annot-app/style.css` | Copied visual language. Added prototype notices and AAAIM overview segment colours. Unused analytics, start-page, BioModels and knowledge-pack styling remains unused. |
| `frontend/src/main.rs` | `crates/annot-app/src/views.rs` | Adapted application shell, Molecules/Reactions lists, overview progress presentation, reaction equation chips, annotation editor, Suggestions list, Help/About, and accept/reject/restore/edit controls. Native `Session`, pack identifiers, inference refresh and pack-backed candidate lookup were replaced by a provider-neutral interchange-contract view. |
| `frontend/index.html` | `crates/annot-app/index.html` | Reused Trunk HTML shell only. Knowledge-pack copy and GoatCounter analytics were excluded. |

This work is not an official PathwayAnnotator or AAAIM release and does not
imply upstream endorsement. The PathwayAnnotator knowledge pack and its
datasets are not redistributed.
