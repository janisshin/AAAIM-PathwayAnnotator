//! Saved-output AAAIM annotation review prototype.
//!
//! Presentation patterns follow PathwayAnnotator
//! `crates/annot-app/src/views.rs` at revision
//! `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`. Native session, pack and
//! inference behavior is replaced by the AAAIM interchange contract.

use leptos::prelude::*;
use serde_json::{json, Value};
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::{spawn_local, JsFuture};
use web_sys::{Headers, Request, RequestInit, Response};

mod session_log;
mod species_annotation;
use session_log::{SessionLog, SessionLogPanel, Severity};
use species_annotation::{SpeciesConfig, SpeciesControls, SpeciesStatus};

const DISPLAY_LIMIT: usize = 5;

fn main() {
    console_error_panic_hook::set_once();
    leptos::mount::mount_to_body(App);
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Tab {
    Molecules,
    Reactions,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Filter {
    All,
    Review,
    Identified,
    Nothing,
    NotRun,
}

#[derive(Clone, Copy)]
struct Ctx {
    document: RwSignal<Option<Value>>,
    log: SessionLog,
    tab: RwSignal<Tab>,
    filter: RwSignal<Filter>,
    selected: RwSignal<Option<(String, String)>>,
    return_to: RwSignal<Option<String>>,
    pinned: RwSignal<Option<(String, usize)>>,
    help: RwSignal<bool>,
    about: RwSignal<bool>,
    loading: RwSignal<bool>,
    importing: RwSignal<bool>,
    run_request: RwSignal<bool>,
    species_config: RwSignal<bool>,
}

#[component]
fn App() -> impl IntoView {
    let ctx = Ctx {
        document: RwSignal::new(None),
        log: SessionLog::new(),
        tab: RwSignal::new(Tab::Molecules),
        filter: RwSignal::new(Filter::All),
        selected: RwSignal::new(None),
        return_to: RwSignal::new(None),
        pinned: RwSignal::new(None),
        help: RwSignal::new(false),
        about: RwSignal::new(false),
        loading: RwSignal::new(true),
        importing: RwSignal::new(false),
        run_request: RwSignal::new(false),
        species_config: RwSignal::new(false),
    };
    provide_context(ctx);
    provide_context(species_annotation::Configuration::new());
    ctx.log.write(Severity::Info, "Application initialized.");

    Effect::new(move |_| {
        spawn_local(async move {
            match fetch_json("GET", "/api/contract", None, None).await {
                Ok(value) => {
                    let initial = if imported_model(&value) {
                        "Current imported model session loaded."
                    } else {
                        "Saved-output review session loaded."
                    };
                    ctx.log.write(Severity::Info, initial);
                    species_annotation::log_events(ctx.log, None, &value);
                    ctx.document.set(Some(value));
                }
                Err(err) => log_failure(ctx.log, "Could not load the model session", err),
            }
            ctx.loading.set(false);
        });
    });

    view! {
        <header class="top">
            <h1>"PathwayAnnotator"</h1>
            <span class="file">
                {move || {
                    ctx.document.get().map(|doc| {
                        doc.get("display_name").and_then(Value::as_str).map(str::to_owned)
                            .unwrap_or_else(|| text(&doc, "model_id"))
                    }).unwrap_or_else(|| "AAAIM saved-output review".into())
                }}
            </span>
            <span class="actions">
                <label class="button open-model">
                    "Open model"
                    <input
                        type="file"
                        accept=".xml,.sbml,application/xml"
                        aria-label="Open model"
                        disabled=move || ctx.document.with(|doc| doc.as_ref().is_none_or(species_annotation::active))
                            || ctx.importing.get() || ctx.run_request.get()
                        on:change=move |event| {
                            let input = event_target::<web_sys::HtmlInputElement>(&event);
                            if let Some(file) = input.files().and_then(|files| files.get(0)) {
                                open_model(file, ctx);
                            }
                            input.set_value("");
                        }
                    />
                </label>
                <SpeciesControls/>
                <button
                    class="link"
                    title="How to use the annotator"
                    aria-expanded=move || ctx.help.get().to_string()
                    on:click=move |_| ctx.help.update(|value| *value = !*value)
                >
                    "Help"
                </button>
                <button
                    class="link"
                    title="What this is, where its data comes from, and the data licenses"
                    aria-expanded=move || ctx.about.get().to_string()
                    on:click=move |_| ctx.about.update(|value| *value = !*value)
                >
                    "About"
                </button>
            </span>
        </header>
        <main>
            <SessionLogPanel log=ctx.log/>
            <p class="notice">{move || {
                if ctx.document.with(|doc| doc.as_ref().is_some_and(imported_model)) {
                    "Local SBML model · Read-only source · Species review"
                } else {
                    "Synthetic saved AAAIM results · Review decisions only"
                }
            }}</p>
            <SpeciesConfig/>
            <SpeciesStatus/>
            {move || ctx.document.get().and_then(|doc| doc.get("import_notices").cloned())
                .and_then(|notices| notices.as_array().cloned())
                .unwrap_or_default().into_iter().filter_map(|notice| notice.as_str().map(str::to_owned))
                .map(|notice| view! { <p class="notice">{notice}</p> }).collect_view()}
            <Show when=move || ctx.loading.get()>
                <p class="loading">"Loading saved interchange results…"</p>
            </Show>
            <Show when=move || ctx.document.get().is_some()>
                <Show when=move || ctx.document.with(|doc| !doc.as_ref().is_some_and(imported_model))>
                    <Intro/>
                </Show>
                <Overview/>
                <Tabs/>
                <ItemList/>
            </Show>
            <Help/>
            <About/>
        </main>
    }
}

#[component]
fn Intro() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    view! {
        <section class="intro">
            <p>
                "Annotating a model links each molecule and reaction to the database entry it "
                "stands for (ChEBI, Rhea, KEGG, UniProt, NCBI Gene and others), so people and software "
                "can tell what it is. Annotated models are easier to find, check, reuse and combine."
            </p>
            <p>
                "Below, each element shows its current model annotation or AAAIM suggestion. Open "
                <b>"Details"</b>
                " to see the evidence and check the entry, then "
                <b>"Accept"</b>
                " or "
                <b>"Reject"</b>
                ". Review decisions are recorded separately from the saved engine results and are not "
                "written back to the model in this prototype. "
                <button class="link" on:click=move |_| ctx.help.set(true)>"More help"</button>
            </p>
        </section>
    }
}

#[component]
fn Overview() -> impl IntoView {
    view! {
        <section class="overview">
            <Progress title="Molecules" kind="species"/>
            <Progress title="Reactions" kind="reaction"/>
        </section>
    }
}

#[component]
fn Progress(title: &'static str, kind: &'static str) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let counts = move || {
        ctx.document.get().map(|doc| summary_counts(&doc, kind)).unwrap_or_default()
    };
    let pct = move |n: usize| {
        let total = counts().total;
        if total == 0 { 0.0 } else { 100.0 * n as f64 / total as f64 }
    };
    view! {
        <div class="progress">
            <div class="progress-head">
                <b>{title}</b>
                <span>{move || {
                    let c = counts();
                    format!("{} of {} identified", c.identified, c.total)
                }}</span>
            </div>
            <div class="bar" role="img" aria-label=move || {
                let c = counts();
                format!(
                    "{} identified, {} suggested, {} abstained, {} no candidate, {} excluded, {} error, {} not run",
                    c.identified, c.suggested, c.abstained, c.no_candidate, c.excluded, c.error, c.not_run
                )
            }>
                <span class="seg done" style=move || format!("width:{}%", pct(counts().identified))></span>
                <span class="seg high" style=move || format!("width:{}%", pct(counts().suggested))></span>
                <span class="seg abstained" style=move || format!("width:{}%", pct(counts().abstained))></span>
                <span class="seg excluded" style=move || format!("width:{}%", pct(counts().excluded))></span>
                <span class="seg error" style=move || format!("width:{}%", pct(counts().error))></span>
                <span class="seg not-run" style=move || format!("width:{}%", pct(counts().not_run))></span>
            </div>
            <div class="legend">
                <span><i class="dot done"></i>{move || format!("identified {}", counts().identified)}</span>
                <span><i class="dot high"></i>{move || format!("suggested {}", counts().suggested)}</span>
                <span><i class="dot abstained"></i>{move || format!("abstained {}", counts().abstained)}</span>
                <span><i class="dot unknown"></i>{move || format!("no candidate {}", counts().no_candidate)}</span>
                <span><i class="dot excluded"></i>{move || format!("excluded {}", counts().excluded)}</span>
                <span><i class="dot error"></i>{move || format!("error {}", counts().error)}</span>
                <Show when=move || ctx.document.with(|doc| doc.as_ref().is_some_and(imported_model))>
                    <span><i class="dot not-run"></i>{move || format!("Not run {}", counts().not_run)}</span>
                </Show>
            </div>
        </div>
    }
}

#[component]
fn Tabs() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let tab_button = move |tab: Tab, label: &'static str| {
        view! {
            <button
                role="tab"
                class="tab"
                class:active=move || ctx.tab.get() == tab
                aria-selected=move || (ctx.tab.get() == tab).to_string()
                on:click=move |_| {
                    ctx.tab.set(tab);
                    ctx.selected.set(None);
                }
            >
                {label}
            </button>
        }
    };
    let filter_button = move |filter: Filter, label: &'static str| {
        view! {
            <button
                class="chip-filter"
                class:active=move || ctx.filter.get() == filter
                on:click=move |_| ctx.filter.set(filter)
            >
                {label}
            </button>
        }
    };
    view! {
        <nav class="tabs" role="tablist">
            {tab_button(Tab::Molecules, "Molecules")}
            {tab_button(Tab::Reactions, "Reactions")}
            <span class="filters">
                {filter_button(Filter::All, "All")}
                {filter_button(Filter::Review, "To review")}
                {filter_button(Filter::Identified, "Identified")}
                {filter_button(Filter::Nothing, "No suggestion")}
                <Show when=move || ctx.document.with(|doc| doc.as_ref().is_some_and(imported_model))>
                    {filter_button(Filter::NotRun, "Not run")}
                </Show>
            </span>
        </nav>
    }
}

#[component]
fn ItemList() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let items = move || {
        ctx.document.get().map(|doc| {
            let kind = if ctx.tab.get() == Tab::Molecules { "species" } else { "reaction" };
            elements_of(&doc, kind)
                .into_iter()
                .filter(|item| filter_keeps(&doc, item, ctx.filter.get()))
                .collect::<Vec<_>>()
        }).unwrap_or_default()
    };
    let back = move || {
        let reaction = ctx.return_to.get()?;
        if ctx.tab.get() != Tab::Molecules {
            return None;
        }
        let name = ctx.document.get().and_then(|doc| {
            find_element(&doc, "reaction", &reaction).map(display_name)
        })?;
        Some(view! {
            <div class="back">
                <button on:click=move |_| {
                    ctx.return_to.set(None);
                    ctx.tab.set(Tab::Reactions);
                    ctx.selected.set(Some(("reaction".into(), reaction.clone())));
                }>
                    {format!(" Back to reaction {name}")}
                </button>
            </div>
        })
    };
    view! {
        {back}
        <Show when=move || ctx.tab.get() == Tab::Molecules>
            <div class="molecules-head" role="row">
                <span class="name">"Molecule"</span>
                <span class="id">"SId"</span>
                <span
                    class="source"
                    title="Existing model means a whole-entity biological identity already present in the imported model. AAAIM means proposals currently available for review. It does not mean an annotation has been applied to the model."
                >
                    "Annotation source"
                </span>
                <span class="what">"Status"</span>
            </div>
        </Show>
        <ul class="items">
            <For
                each=items
                key=|item| (
                    text(&item["identity"], "model_revision"),
                    text(&item["identity"], "element_kind"),
                    text(&item["identity"], "sid"),
                )
                children=move |item| view! { <Item item=item/> }
            />
        </ul>
        <Show when=move || items().is_empty()>
            <p class="empty">"Nothing here with this filter."</p>
        </Show>
    }
}

#[component]
fn Item(item: Value) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let kind = text(&item["identity"], "element_kind");
    let sid = text(&item["identity"], "sid");
    let is_reaction = kind == "reaction";
    let kind_row = kind.clone();
    let sid_row = sid.clone();
    let kind_open = kind.clone();
    let sid_open = sid.clone();
    let kind_aria = kind.clone();
    let sid_aria = sid.clone();
    let kind_label = kind.clone();
    let sid_label = sid.clone();
    let kind_btn = kind.clone();
    let sid_btn = sid.clone();
    let kind_show = kind.clone();
    let sid_show = sid.clone();
    let kind_dot = kind.clone();
    let sid_dot = sid.clone();
    let kind_source = kind.clone();
    let sid_source = sid.clone();
    let item_eq = item.clone();
    let item_what = item.clone();
    view! {
        <li class="item" class:open=move || ctx.selected.get() == Some((kind_open.clone(), sid_open.clone()))>
            <div class="row" on:click=move |_| {
                ctx.selected.update(|current| {
                    let next = (kind_row.clone(), sid_row.clone());
                    *current = if current.as_ref() == Some(&next) { None } else { Some(next) };
                });
            }>
                <span class=move || {
                    let Some(doc) = ctx.document.get() else { return "dot".to_string() };
                    let Some(current) = find_element(&doc, &kind_dot, &sid_dot) else { return "dot".to_string() };
                    format!("dot {}", category_class(summary_category(&doc, current)))
                }></span>
                <span class="name">{display_name(&item)}</span>
                <span class="id">{text(&item["identity"], "sid")}</span>
                {(!is_reaction).then(|| view! {
                    <span class="source" title="Existing model means a whole-entity biological identity already present in the imported model. AAAIM means proposals currently available for review. It does not mean an annotation has been applied to the model.">
                        {move || {
                            let Some(doc) = ctx.document.get() else { return "—".to_string() };
                            let Some(current) = find_element(&doc, &kind_source, &sid_source) else { return "—".to_string() };
                            annotation_source(&doc, current)
                        }}
                    </span>
                })}
                {move || row_what(ctx, &item_what)}
                <button
                    class="disclose"
                    aria-expanded=move || {
                        (ctx.selected.get() == Some((kind_aria.clone(), sid_aria.clone()))).to_string()
                    }
                    title="Show the suggestions, their evidence and the current annotation"
                    on:click=move |ev| {
                        ev.stop_propagation();
                        ctx.selected.update(|current| {
                            let next = (kind_btn.clone(), sid_btn.clone());
                            *current = if current.as_ref() == Some(&next) { None } else { Some(next) };
                        });
                    }
                >
                    {move || {
                        if ctx.selected.get() == Some((kind_label.clone(), sid_label.clone())) {
                            "Hide"
                        } else {
                            "Details"
                        }
                    }}
                </button>
            </div>
            {is_reaction.then(|| view! { <Equation item=item_eq.clone()/> })}
            <Show when=move || ctx.selected.get() == Some((kind_show.clone(), sid_show.clone()))>
                <Details kind=kind.clone() sid=text(&item["identity"], "sid")/>
            </Show>
        </li>
    }
}

fn row_what(ctx: Ctx, item: &Value) -> AnyView {
    let Some(doc) = ctx.document.get() else {
        return ().into_any();
    };
    let kind = text(&item["identity"], "element_kind");
    let sid = text(&item["identity"], "sid");
    let Some(current) = find_element(&doc, &kind, &sid) else {
        return ().into_any();
    };
    let category = summary_category(&doc, current);
    match category {
        "identified" => {
            let annotation = identification_annotation(current);
            let label = annotation.map(annotation_name).unwrap_or_else(|| display_name(current));
            let url = annotation.and_then(annotation_url);
            view! {
                <span class="what">"Identified as " {check_link(label, url)}</span>
            }.into_any()
        }
        "suggested" => {
            let shown = display_candidates(&doc, current);
            let first = shown.first().map(|item| item.group.clone());
            let endorsed = shown.first().map(|item| item.endorsed).unwrap_or(false);
            let label = first.as_ref().map(proposal_name).unwrap_or_else(|| "suggestion".into());
            let url = first.as_ref().and_then(|group| proposal_url(group));
            let proposal_id = first.as_ref().map(|group| text(group, "proposal_id")).unwrap_or_default();
            let accepted = latest_proposal_state(&doc, current, &proposal_id).as_deref() == Some("accepted");
            let current_item = current.clone();
            view! {
                <span class="what">
                    {check_link(label, url)}
                    {endorsed.then(|| view! { <span class="badge high">"AAAIM recommendation"</span> })}
                    {accepted.then(|| view! { <span class="badge">"Accepted review"</span> })}
                </span>
                <button
                    class="accept"
                    on:click={
                        let proposal_id = proposal_id.clone();
                        let current_item = current_item.clone();
                        move |ev: web_sys::MouseEvent| {
                            ev.stop_propagation();
                            submit_engine_review(&current_item, &proposal_id, "accepted", ctx);
                        }
                    }
                >
                    "Accept"
                </button>
                <button
                    class="reject"
                    title="Not this: do not suggest it again"
                    on:click={
                        let proposal_id = proposal_id.clone();
                        move |ev: web_sys::MouseEvent| {
                            ev.stop_propagation();
                            submit_engine_review(&current_item, &proposal_id, "rejected", ctx);
                        }
                    }
                >
                    "Reject"
                </button>
            }.into_any()
        }
        "abstained" => view! {
            <span class="what muted">
                {if display_candidates(&doc, current).is_empty() {
                    "Abstained: no candidate was endorsed"
                } else {
                    "Abstained: open Details to inspect ranked alternatives"
                }}
            </span>
        }.into_any(),
        "no_candidate" => view! { <span class="what muted">"No candidate"</span> }.into_any(),
        "not_run" => view! { <span class="what muted">"Not run"</span> }.into_any(),
        "excluded" => view! { <span class="what muted">"Excluded"</span> }.into_any(),
        _ => {
            let status = engine_status(current);
            view! { <span class="what muted">{format!("Error: {}", status_label(&status))}</span> }.into_any()
        }
    }
}

#[component]
fn Equation(item: Value) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let participants = item.get("participants").cloned().unwrap_or(json!({}));
    let reactant_count = participants["reactants"].as_array().map_or(0, Vec::len);
    let product_count = participants["products"].as_array().map_or(0, Vec::len);
    let reversible = item.get("reversible").and_then(Value::as_bool).unwrap_or(false);
    let reaction = text(&item["identity"], "sid");
    view! {
        <div class="equation">
            {side_chips(ctx, &reaction, &participants, "reactants", 0)}
            <span class="arrow">{if reversible { " ⇌ " } else { " → " }}</span>
            {side_chips(ctx, &reaction, &participants, "products", reactant_count)}
            {modifier_chips(ctx, &reaction, &participants, reactant_count + product_count)}
        </div>
    }
}

fn side_chips(_ctx: Ctx, reaction: &str, participants: &Value, role: &str, offset: usize) -> AnyView {
    let items = participants.get(role).and_then(Value::as_array).cloned().unwrap_or_default();
    let count = items.len();
    items
        .into_iter()
        .enumerate()
        .map(|(index, participant)| {
            view! {
                <Chip
                    reaction=reaction.to_string()
                    position=offset + index
                    species_sid=text(&participant, "sid")
                    stoichiometry=participant.get("stoichiometry").and_then(Value::as_f64).unwrap_or(1.0)
                />
                {(index + 1 < count).then_some(" + ")}
            }
        })
        .collect_view()
        .into_any()
}

fn modifier_chips(ctx: Ctx, reaction: &str, participants: &Value, offset: usize) -> AnyView {
    let items = participants.get("modifiers").and_then(Value::as_array).cloned().unwrap_or_default();
    if items.is_empty() {
        return ().into_any();
    }
    view! {
        <span class="modifiers">
            "  (modified by "
            {side_chips(ctx, reaction, participants, "modifiers", offset)}
            ")"
        </span>
    }
    .into_any()
}

#[component]
fn Chip(reaction: String, position: usize, species_sid: String, stoichiometry: f64) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let key = (reaction.clone(), position);
    let key_pin = key.clone();
    let key_click = key.clone();
    let card_id = format!("card-{reaction}-{position}");
    let species_for_name = species_sid.clone();
    let species_for_class = species_sid.clone();
    let species_nav = species_sid.clone();
    let reaction_nav = reaction.clone();
    let label = move || {
        ctx.document.get().and_then(|doc| {
            find_element(&doc, "species", &species_for_name).map(|item| {
                let name = display_name(item);
                if (stoichiometry - 1.0).abs() < f64::EPSILON {
                    name
                } else {
                    format!("{stoichiometry} {name}")
                }
            })
        }).unwrap_or_else(|| species_sid.clone())
    };
    let class = move || {
        ctx.document.get().and_then(|doc| {
            find_element(&doc, "species", &species_for_class).map(|item| {
                format!("chip {}", category_class(summary_category(&doc, item)))
            })
        }).unwrap_or_else(|| "chip".into())
    };
    view! {
        <span class="chip-wrap" class:pinned=move || ctx.pinned.get() == Some(key_pin.clone())>
            <button
                class=class
                aria-expanded=move || (ctx.pinned.get() == Some(key.clone())).to_string()
                aria-controls=card_id.clone()
                on:click=move |ev: web_sys::MouseEvent| {
                    ev.stop_propagation();
                    ctx.pinned.update(|current| {
                        *current = if current.as_ref() == Some(&key_click) { None } else { Some(key_click.clone()) };
                    });
                }
            >
                {label}
            </button>
            <span class="chip-card" id=card_id on:click=|ev: web_sys::MouseEvent| ev.stop_propagation()>
                {move || chip_card(ctx, &species_nav, &reaction_nav)}
            </span>
        </span>
    }
}

fn chip_card(ctx: Ctx, species_sid: &str, reaction: &str) -> AnyView {
    let Some(doc) = ctx.document.get() else { return ().into_any() };
    let Some(item) = find_element(&doc, "species", species_sid) else {
        return view! { <div class="chip-card-body"><p class="muted">"Molecule not found."</p></div> }.into_any();
    };
    let category = summary_category(&doc, item);
    let status = match category {
        "identified" => {
            let annotation = identification_annotation(item);
            let label = annotation.map(annotation_name).unwrap_or_else(|| display_name(item));
            view! { <p>"Identified as " <b>{label}</b></p> }.into_any()
        }
        "suggested" => {
            let shown = display_candidates(&doc, item);
            let label = shown.first().map(|row| proposal_name(&row.group)).unwrap_or_default();
            view! { <p>"Suggested: " <b>{label}</b></p> }.into_any()
        }
        other => view! { <p class="muted">{category_label(other)}</p> }.into_any(),
    };
    let shown = display_candidates(&doc, item);
    let suggested = category == "suggested";
    let proposal_id = shown.first().map(|row| text(&row.group, "proposal_id")).unwrap_or_default();
    let url = if category == "identified" {
        identification_annotation(item).and_then(annotation_url)
    } else {
        shown.first().and_then(|row| proposal_url(&row.group)).or_else(|| {
            item.get("existing_annotations")
                .and_then(Value::as_array)
                .and_then(|rows| rows.first())
                .and_then(annotation_url)
        })
    };
    let item_accept = item.clone();
    let item_reject = item.clone();
    let proposal_reject = proposal_id.clone();
    let sid_show = species_sid.to_string();
    let reaction_show = reaction.to_string();
    view! {
        <div class="chip-card-body">
            <div class="chip-card-title">
                <b>{display_name(item)}</b>
                <span class="id">{species_sid.to_string()}</span>
            </div>
            {status}
            <div class="chip-card-actions">
                {url.map(|href| check_link("Check in database".into(), Some(href)))}
                {suggested.then(|| view! {
                    <button class="accept" on:click=move |ev: web_sys::MouseEvent| {
                        ev.stop_propagation();
                        submit_engine_review(&item_accept, &proposal_id, "accepted", ctx);
                    }>"Accept"</button>
                    <button class="reject" on:click=move |ev: web_sys::MouseEvent| {
                        ev.stop_propagation();
                        submit_engine_review(&item_reject, &proposal_reject, "rejected", ctx);
                    }>"Reject"</button>
                })}
                <button class="link" on:click=move |ev: web_sys::MouseEvent| {
                    ev.stop_propagation();
                    ctx.pinned.set(None);
                    ctx.return_to.set(Some(reaction_show.clone()));
                    ctx.tab.set(Tab::Molecules);
                    ctx.filter.set(Filter::All);
                    ctx.selected.set(Some(("species".into(), sid_show.clone())));
                }>"Show in Molecules list"</button>
            </div>
        </div>
    }
    .into_any()
}

#[component]
fn Details(kind: String, sid: String) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let current = {
        let kind = kind.clone();
        let sid = sid.clone();
        move || ctx.document.get().and_then(|doc| find_element(&doc, &kind, &sid).cloned())
    };
    view! {
        <div class="details">
            {move || current().map(|item| {
                let Some(doc) = ctx.document.get() else { return ().into_any() };
                let classification = item.get("entity_classification").and_then(Value::as_str).unwrap_or("");
                view! {
                    <p>
                        <b>{display_name(&item)}</b>
                        " · SId "
                        <code>{text(&item["identity"], "sid")}</code>
                        {(!classification.is_empty()).then(|| format!(" · {classification}"))}
                        {item.get("compartment_id").and_then(Value::as_str).map(|sid| format!(" · Compartment {sid}"))}
                    </p>
                    {if imported_model(&doc) {
                        view! {
                            {item.get("existing_annotations")
                                .filter(|annotations| annotations.as_array().is_some_and(|rows| !rows.is_empty()))
                                .map(|annotations| view! {
                                    <h4>"Existing model annotations"</h4>
                                    <p class="muted">"These annotations originated from the imported SBML. Their presence does not mean AAAIM has scientifically validated them."</p>
                                    {annotation_list(Some(annotations), true)}
                                })}
                            {aaaim_details(&doc, &item, ctx)}
                        }.into_any()
                    } else {
                        view! {
                            <AnnotationEditor item=item.clone()/>
                            {aaaim_details(&doc, &item, ctx)}
                        }.into_any()
                    }}
                }.into_any()
            })}
        </div>
    }
}

#[component]
fn AnnotationEditor(item: Value) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let add_q = RwSignal::new("is".to_string());
    let add_text = RwSignal::new(String::new());
    let add_scope = RwSignal::new("whole_entity".to_string());
    let add_component = RwSignal::new(String::new());
    let existing = item.get("existing_annotations").and_then(Value::as_array).cloned().unwrap_or_default();
    let item_add = item.clone();
    view! {
        <div class="annotation">
            {(!existing.is_empty()).then(|| view! {
                <h4>"Existing model annotations"</h4>
                <p class="muted">"These annotations were already recorded on the model element. They are distinct from AAAIM recommendations."</p>
                <ul class="terms edit">
                    {existing.into_iter().map(|annotation| {
                    let url = annotation_url(&annotation).unwrap_or_default();
                    let term = text(&annotation, "term");
                    let qualifier = text(&annotation, "qualifier");
                    let label = annotation.get("label").and_then(Value::as_str).unwrap_or("").to_string();
                    let component = annotation.get("component_name").and_then(Value::as_str).unwrap_or("").to_string();
                    let item_remove = item.clone();
                    let annotation_remove = annotation.clone();
                    view! {
                        <li>
                            <select class="qualifier-menu" disabled=true>
                                <option>{if qualifier.is_empty() { "is".to_string() } else { qualifier.clone() }}</option>
                            </select>
                            {if url.is_empty() {
                                view! { <span>{term.clone()}</span> }.into_any()
                            } else {
                                view! { <a href=url.clone() target="_blank" rel="noopener noreferrer">{term.clone()}</a> }.into_any()
                            }}
                            {(!label.is_empty()).then(|| view! { <span class="muted">{label.clone()}</span> })}
                            {(!component.is_empty()).then(|| view! { <span class="muted">{format!("component {component}")}</span> })}
                            <button
                                class="link"
                                title="Record a proposed removal without changing the model"
                                on:click=move |_| submit_manual_edit(
                                    &item_remove,
                                    "remove",
                                    &text(&annotation_remove, "term"),
                                    &text(&annotation_remove, "qualifier"),
                                    annotation_remove.get("scope").and_then(Value::as_str).unwrap_or("whole_entity"),
                                    annotation_remove.get("component_id").and_then(Value::as_str).unwrap_or(""),
                                    ctx,
                                )
                            >
                                "Remove"
                            </button>
                        </li>
                    }
                    }).collect_view()}
                </ul>
            })}
            <div class="add-term">
                <span class="muted">"Add: this "</span>
                <select class="qualifier-menu" on:change=move |ev| add_q.set(event_target_value(&ev))>
                    <option value="is">"is"</option>
                    <option value="isVersionOf">"is a version of"</option>
                    <option value="hasPart">"has part"</option>
                    <option value="isDescribedBy">"is described by"</option>
                    <option value="isEncodedBy">"is encoded by"</option>
                    <option value="encodes">"encodes"</option>
                </select>
                <input
                    type="text"
                    placeholder="CHEBI:15422, uniprot:P12345 or a URL"
                    prop:value=move || add_text.get()
                    on:input=move |ev| add_text.set(event_target_value(&ev))
                />
                <select on:change=move |ev| add_scope.set(event_target_value(&ev))>
                    <option value="whole_entity">"Whole entity"</option>
                    <option value="component">"Component"</option>
                </select>
                <input
                    placeholder="Component id"
                    prop:value=move || add_component.get()
                    on:input=move |ev| add_component.set(event_target_value(&ev))
                />
                <button on:click=move |_| {
                    submit_manual_edit(
                        &item_add,
                        "add",
                        &add_text.get(),
                        &add_q.get(),
                        &add_scope.get(),
                        &add_component.get(),
                        ctx,
                    );
                    add_text.set(String::new());
                }>"Add"</button>
            </div>
            <p class="hint">
                "\"is\" says it is that entry; \"is a version of\" points to a more general one; \"has part\" lists the members of a complex. "
                "Recorded edits stay distinct from engine recommendations and from annotations already on the model."
            </p>
        </div>
    }
}

fn aaaim_details(doc: &Value, item: &Value, ctx: Ctx) -> AnyView {
    let message = aaaim_details_message(doc, item, imported_model(doc));
    view! {
        <h4>"AAAIM annotation results"</h4>
        {message.map(|text| view! { <p class="muted">{text}</p> })}
        {result_candidates(doc, item, ctx)}
        {rejected_panel(doc, item, ctx)}
    }
    .into_any()
}

fn result_candidates(doc: &Value, item: &Value, ctx: Ctx) -> AnyView {
    let shown = display_candidates(doc, item);
    if shown.is_empty() {
        return ().into_any();
    }
    let total = engine_proposals(item)
        .iter()
        .filter(|group| latest_proposal_state(doc, item, &text(group, "proposal_id")).as_deref() != Some("rejected"))
        .count();
    let hidden = total.saturating_sub(shown.len());
    let (recommended, alternatives): (Vec<_>, Vec<_>) = shown.into_iter().enumerate()
        .partition(|(_, candidate)| candidate.endorsed);
    let heading = if recommended.len() == 1 { "Recommended annotation" } else { "Recommended annotations" };
    let abstained = item["engine_result"]["status"].as_str() == Some("abstention");
    view! {
        {(!recommended.is_empty()).then(|| view! {
            <section aria-label=heading>
                <h5>{heading}</h5>
                {recommended.into_iter().map(|(index, displayed)| {
                    candidate_card(doc, item, displayed, index, ctx)
                }).collect_view()}
            </section>
        })}
        {(!alternatives.is_empty()).then(|| view! {
            <section aria-label="Ranked alternatives">
                <h5>"Ranked alternatives"</h5>
                {abstained.then(|| view! {
                    <p class="muted">"These candidates were retrieved but not endorsed by AAAIM."</p>
                })}
                {(!abstained && item["engine_result"]["ranking_provenance"].as_str() == Some("retrieval")).then(|| view! {
                    <p class="muted">"These candidates keep AAAIM retrieval order. Rank 1 is not treated as an LLM-endorsed recommendation."</p>
                })}
                {alternatives.into_iter().map(|(index, displayed)| {
                    candidate_card(doc, item, displayed, index, ctx)
                }).collect_view()}
            </section>
        })}
        {(hidden > 0).then(|| view! {
            <p class="muted">{format!("More saved candidates beyond this preview: {hidden}.")}</p>
        })}
    }
    .into_any()
}

fn candidate_card(doc: &Value, item: &Value, displayed: Displayed, index: usize, ctx: Ctx) -> AnyView {
    let group = displayed.group;
    let proposal_id = text(&group, "proposal_id");
    let accepted = latest_proposal_state(doc, item, &proposal_id).as_deref() == Some("accepted");
    let name = proposal_name(&group);
    let url = proposal_url(&group);
    let item_accept = item.clone();
    let item_reject = item.clone();
    let proposal_accept = proposal_id.clone();
    let proposal_reject = proposal_id.clone();
    view! {
        <div class="cand" class:is-accepted=accepted>
            <div class="cand-head">
                <span class="rank">{index + 1}</span>
                {check_link(name, url)}
                <span class="ids">{proposal_ids(&group)}</span>
                {displayed.endorsed.then(|| view! { <span class="badge high">"AAAIM recommendation"</span> })}
                {if accepted {
                    view! { <span class="accepted">" Accepted as a review decision"</span> }.into_any()
                } else {
                    view! {
                        <span class="cand-actions">
                            <button class="accept" on:click=move |_| {
                                submit_engine_review(&item_accept, &proposal_accept, "accepted", ctx);
                            }>"Accept"</button>
                            <button class="reject" title="Not this: do not suggest it again" on:click=move |_| {
                                submit_engine_review(&item_reject, &proposal_reject, "rejected", ctx);
                            }>"Reject"</button>
                        </span>
                    }.into_any()
                }}
            </div>
            {annotation_list(group.get("annotations"), false)}
            {score_line(&group)}
            {candidate_evidence(item, &group)}
        </div>
    }
    .into_any()
}

fn rejected_panel(doc: &Value, item: &Value, ctx: Ctx) -> AnyView {
    let rejected: Vec<Value> = engine_proposals(item)
        .into_iter()
        .filter(|group| latest_proposal_state(doc, item, &text(group, "proposal_id")).as_deref() == Some("rejected"))
        .collect();
    if rejected.is_empty() {
        return ().into_any();
    }
    view! {
        <h5>"Rejected"</h5>
        <ul class="rejected">
            {rejected.into_iter().map(|group| {
                let item_restore = item.clone();
                let proposal_id = text(&group, "proposal_id");
                view! {
                    <li>
                        <span>{proposal_name(&group)}</span>
                        " "
                        <span class="ids">{proposal_ids(&group)}</span>
                        <button class="link" on:click=move |_| {
                            submit_engine_review(&item_restore, &proposal_id, "unreviewed", ctx);
                        }>"Restore"</button>
                    </li>
                }
            }).collect_view()}
        </ul>
    }
    .into_any()
}

#[component]
fn Help() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    view! {
        <Show when=move || ctx.help.get()>
            <div class="about-backdrop" on:click=move |_| ctx.help.set(false)></div>
            <div class="about help" role="dialog" aria-label="Help">
                <div class="shortcuts-head">
                    <h3>"How to use this saved-output review"</h3>
                    <button class="link" on:click=move |_| ctx.help.set(false)>"Close"</button>
                </div>
                <h4>"What it is for"</h4>
                <p>
                    "This prototype reviews AAAIM recommendations for molecules and reactions. "
                    "AAAIM is the annotation engine. The interface follows PathwayAnnotator’s review layout."
                </p>
                <h4>"A good way to work"</h4>
                <ol>
                    <li>"Open Details to inspect existing model annotations separately from AAAIM recommendations and ranked alternatives."</li>
                    <li>"Annotation source reports whether a whole-entity identity already exists, whether AAAIM proposals are currently available, both, or neither. AAAIM in that column does not mean an annotation has been applied to the model."</li>
                    <li>"Follow a database link to check the supplied identifier. This prototype does not search external databases."</li>
                    <li>"Accept or Reject a candidate, or record a manual Add/Remove. These actions record review decisions only."</li>
                    <li>"Restore a rejected candidate if it should be considered again."</li>
                    <li>"Use a reaction equation chip to inspect a participating molecule, then return to the reaction."</li>
                </ol>
                <h4>"Summary categories"</h4>
                <ul>
                    <li><b>"Identified"</b>": the model already has a whole-entity biological identity. Accepting a recommendation does not mark the model as annotated, and presence in the imported model is not AAAIM validation."</li>
                    <li><b>"Suggested"</b>": AAAIM supplied a recommendation that is still available for review."</li>
                    <li><b>"Abstained"</b>": AAAIM did not endorse a recommendation. Ranked alternatives may still be shown."</li>
                    <li><b>"No candidate"</b>": no remaining candidate is available."</li>
                    <li><b>"Excluded"</b>": the element was structurally excluded."</li>
                    <li><b>"Error"</b>": a technical failure, unavailable result or unsupported status. Details keep those causes distinct."</li>
                </ul>
                <p>
                    "Retrieval scores and provider confidence are shown with their candidates. They are not PathwayAnnotator "
                    "high/likely/uncertain confidence levels."
                </p>
            </div>
        </Show>
    }
}

#[component]
fn About() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    view! {
        <Show when=move || ctx.about.get()>
            <div class="about-backdrop" on:click=move |_| ctx.about.set(false)></div>
            <div class="about" role="dialog" aria-label="About">
                <div class="shortcuts-head">
                    <h3>"About this review prototype"</h3>
                    <button class="link" on:click=move |_| ctx.about.set(false)>"Close"</button>
                </div>
                <p>
                    "AAAIM-PathwayAnnotator is an optional AAAIM extension. AAAIM supplies annotation computation. "
                    "The graphical review workflow is adapted from PathwayAnnotator."
                </p>
                <p>
                    "PathwayAnnotator source: "
                    <a href="https://github.com/sys-bio/PathwayAnnotator" target="_blank" rel="noopener noreferrer">
                        "sys-bio/PathwayAnnotator"
                    </a>
                    " at revision "
                    <code>"f3c4448ec78f5bad22b734b076f4e37ab62bd8bd"</code>
                    " (MIT or Apache-2.0). Copyright (c) 2026 Herbert Sauro."
                </p>
                <p>
                    "This prototype loads synthetic saved interchange results on the local machine. "
                    "It does not download a knowledge pack, run AAAIM, search online databases, or save SBML."
                </p>
            </div>
        </Show>
    }
}

#[derive(Clone)]
struct Displayed {
    group: Value,
    endorsed: bool,
}

#[derive(Default, Clone, Copy)]
struct Counts {
    identified: usize,
    suggested: usize,
    abstained: usize,
    no_candidate: usize,
    excluded: usize,
    error: usize,
    not_run: usize,
    total: usize,
}

fn display_candidates(document: &Value, element: &Value) -> Vec<Displayed> {
    let engine = element.get("engine_result").cloned().unwrap_or(json!({}));
    let recommendations: Vec<Value> = engine
        .get("recommendations")
        .and_then(Value::as_array)
        .cloned()
        .unwrap_or_default()
        .into_iter()
        .filter(|group| latest_proposal_state(document, element, &text(group, "proposal_id")).as_deref() != Some("rejected"))
        .collect();
    let alternatives: Vec<Value> = engine
        .get("alternatives")
        .and_then(Value::as_array)
        .cloned()
        .unwrap_or_default()
        .into_iter()
        .filter(|group| latest_proposal_state(document, element, &text(group, "proposal_id")).as_deref() != Some("rejected"))
        .collect();
    let mut displayed = Vec::new();
    if !recommendations.is_empty() {
        for group in &recommendations {
            displayed.push(Displayed { group: group.clone(), endorsed: true });
        }
        let remaining = if recommendations.len() > DISPLAY_LIMIT {
            0
        } else {
            DISPLAY_LIMIT.saturating_sub(displayed.len())
        };
        for group in alternatives.into_iter().take(remaining) {
            displayed.push(Displayed { group, endorsed: false });
        }
    } else {
        for group in alternatives.into_iter().take(DISPLAY_LIMIT) {
            displayed.push(Displayed { group, endorsed: false });
        }
    }
    displayed
}

fn available_aaaim_proposals(document: &Value, element: &Value) -> bool {
    engine_proposals(element).into_iter().any(|proposal| {
        latest_proposal_state(document, element, &text(&proposal, "proposal_id")).as_deref() != Some("rejected")
    })
}

fn annotation_source(document: &Value, element: &Value) -> String {
    let existing = identification_annotation(element).is_some();
    let aaaim = available_aaaim_proposals(document, element);
    match (existing, aaaim) {
        (true, true) => "Existing model + AAAIM".into(),
        (true, false) => "Existing model".into(),
        (false, true) => "AAAIM".into(),
        (false, false) => "—".into(),
    }
}

fn aaaim_details_message(document: &Value, element: &Value, imported: bool) -> Option<&'static str> {
    if imported && element.get("engine_result").is_none() {
        return Some("Annotation has not been run.");
    }
    let status = engine_status(element);
    let existing = identification_annotation(element).is_some();
    match status.as_str() {
        "abstention" => {
            return Some("AAAIM abstained from recommending an annotation.");
        }
        "structural_exclusion" => {
            return Some("This element was structurally excluded. This is not a successful annotation.");
        }
        "technical_failure" => {
            return Some("Annotation failed technically. No recommendation is available.");
        }
        "unsupported" => {
            return Some("The saved result uses an unsupported status.");
        }
        _ => {}
    }
    if available_aaaim_proposals(document, element) {
        return None;
    }
    if status == "unavailable" && !existing {
        return Some("No saved result is available for this element.");
    }
    if existing {
        Some("No new candidates found. Existing model annotation retained.")
    } else {
        Some("No new candidates found.")
    }
}

fn identification_annotation(element: &Value) -> Option<&Value> {
    element.get("existing_annotations")?.as_array()?.iter().find(|annotation| {
        let has_text = |key: &str| {
            annotation.get(key).and_then(Value::as_str).is_some_and(|value| !value.trim().is_empty())
        };
        // A legacy interchange qualifier is biological unless a family is supplied.
        let biological = annotation.get("qualifier_kind").is_none()
            || annotation["qualifier_kind"].as_str() == Some("biological");
        biological
            && annotation["qualifier"].as_str() == Some("is")
            && annotation["scope"].as_str() == Some("whole_entity")
            && !["component_id", "component_name", "component_type"].into_iter().any(has_text)
            && (has_text("term") || has_text("resource_uri")
                || (has_text("namespace") && has_text("accession")))
    })
}

fn summary_category(document: &Value, element: &Value) -> &'static str {
    if identification_annotation(element).is_some() {
        return "identified";
    }
    if imported_model(document) && element.get("engine_result").is_none() {
        return "not_run";
    }
    let status = engine_status(element);
    let visible = display_candidates(document, element);
    match status.as_str() {
        "recommendation_available" => if visible.is_empty() { "no_candidate" } else { "suggested" },
        "abstention" => "abstained",
        "no_candidate" => "no_candidate",
        "structural_exclusion" => "excluded",
        _ => "error",
    }
}

fn summary_counts(document: &Value, kind: &str) -> Counts {
    let mut counts = Counts::default();
    for element in elements_of(document, kind) {
        counts.total += 1;
        match summary_category(document, &element) {
            "identified" => counts.identified += 1,
            "suggested" => counts.suggested += 1,
            "abstained" => counts.abstained += 1,
            "no_candidate" => counts.no_candidate += 1,
            "excluded" => counts.excluded += 1,
            "not_run" => counts.not_run += 1,
            _ => counts.error += 1,
        }
    }
    counts
}

fn filter_keeps(document: &Value, element: &Value, filter: Filter) -> bool {
    let category = summary_category(document, element);
    match filter {
        Filter::All => true,
        Filter::Review => {
            category == "suggested"
                || (category == "abstained" && !display_candidates(document, element).is_empty())
        }
        Filter::Identified => category == "identified",
        Filter::Nothing => !matches!(category, "identified" | "not_run")
            && display_candidates(document, element).is_empty(),
        Filter::NotRun => category == "not_run",
    }
}

fn latest_proposal_state(document: &Value, element: &Value, proposal_id: &str) -> Option<String> {
    let sid = text(&element["identity"], "sid");
    let kind = text(&element["identity"], "element_kind");
    let mut state = None;
    for decision in document.get("review_decisions").and_then(Value::as_array).into_iter().flatten() {
        if text(&decision["element"], "sid") == sid
            && text(&decision["element"], "element_kind") == kind
            && decision.get("revision_status").and_then(Value::as_str) == Some("current")
            && decision.get("proposal_id").and_then(Value::as_str) == Some(proposal_id)
        {
            state = Some(text(decision, "state"));
        }
    }
    state
}

fn engine_proposals(element: &Value) -> Vec<Value> {
    let engine = element.get("engine_result").cloned().unwrap_or(json!({}));
    let mut groups = engine.get("recommendations").and_then(Value::as_array).cloned().unwrap_or_default();
    groups.extend(engine.get("alternatives").and_then(Value::as_array).cloned().unwrap_or_default());
    groups
}

fn submit_engine_review(item: &Value, proposal_id: &str, state: &str, ctx: Ctx) {
    if proposal_id.is_empty() {
        return;
    }
    let identity = item["identity"].clone();
    let Some(doc) = ctx.document.get() else { return };
    let decision = json!({
        "decision_id": format!("rev-{}-{}-{}", text(&identity, "sid"), state, js_sys::Date::now() as u64),
        "proposal_id": proposal_id,
        "element": identity,
        "model_revision": text(&item["identity"], "model_revision"),
        "run_id": text(&doc, "run_id"),
        "state": state,
        "origin": "user_review",
    });
    post_review(decision, ctx);
}

fn submit_manual_edit(
    item: &Value,
    operation: &str,
    term: &str,
    qualifier: &str,
    scope: &str,
    component_id: &str,
    ctx: Ctx,
) {
    let term = term.trim();
    if term.is_empty() {
        ctx.log.write(Severity::Warning, "Manual edits require an annotation term.");
        return;
    }
    let identity = item["identity"].clone();
    let Some(doc) = ctx.document.get() else { return };
    let mut annotation = json!({
        "term": term,
        "qualifier": qualifier,
        "scope": scope,
    });
    if let Some((namespace, accession)) = term.split_once(':') {
        annotation["namespace"] = json!(namespace);
        annotation["accession"] = json!(accession);
    }
    if scope == "component" {
        if component_id.trim().is_empty() {
            ctx.log.write(Severity::Warning, "Component-scope edits require a component ID.");
            return;
        }
        annotation["component_id"] = json!(component_id.trim());
    }
    let decision = json!({
        "decision_id": format!("rev-{}-manual-{}", text(&identity, "sid"), js_sys::Date::now() as u64),
        "element": identity,
        "model_revision": text(&item["identity"], "model_revision"),
        "run_id": text(&doc, "run_id"),
        "state": "manually_edited",
        "origin": "user_manual_edit",
        "proposed_change": {
            "operation": operation,
            "annotations": [annotation],
        },
    });
    post_review(decision, ctx);
}

fn imported_model(document: &Value) -> bool {
    document["session"]["mode"].as_str() == Some("imported")
}

fn apply_snapshot(ctx: Ctx, next: Value) -> bool {
    let Some(current) = ctx.document.get_untracked() else { return false; };
    let current_session = &current["session"];
    let new_session = &next["session"];
    // The server orders all mutations within one bridge lifetime, including
    // model replacements. Review ledger lengths can shrink on replacement.
    let newer = current_session["bridge_id"].as_str().is_some()
        && current_session["bridge_id"] == new_session["bridge_id"]
        && matches!(
            (current_session["snapshot"].as_u64(), new_session["snapshot"].as_u64()),
            (Some(old), Some(new)) if new > old
        );
    if !newer {
        return false;
    }
    if current_session["id"] != new_session["id"] {
        ctx.selected.set(None);
        ctx.pinned.set(None);
        ctx.return_to.set(None);
        ctx.tab.set(Tab::Molecules);
        ctx.filter.set(Filter::All);
        ctx.species_config.set(false);
    }
    species_annotation::log_events(ctx.log, Some(&current), &next);
    ctx.document.set(Some(next));
    true
}

fn is_current_session(ctx: Ctx, base: &Value) -> bool {
    ctx.document.with_untracked(|doc| {
        doc.as_ref().is_some_and(|current| current["session"]["id"] == base["session"]["id"])
    })
}

fn open_model(file: web_sys::File, ctx: Ctx) {
    let Some(base) = ctx.document.get_untracked() else { return; };
    if species_annotation::active(&base) || ctx.run_request.get_untracked() {
        return;
    }
    let has_reviews = base["review_decisions"].as_array().is_some_and(|rows| !rows.is_empty());
    if has_reviews && !web_sys::window().is_some_and(|window| {
        window.confirm_with_message("Open this model and discard unsaved review decisions?")
            .unwrap_or(false)
    }) {
        return;
    }
    ctx.importing.set(true);
    spawn_local(async move {
        let body = JsValue::from(file);
        match fetch_json("POST", "/api/model", Some((&body, "application/octet-stream")), Some(&base)).await {
            Ok(value) => {
                if apply_snapshot(ctx, value) {
                    ctx.log.write(Severity::Info, "Previous model session replaced.");
                    ctx.log.write(Severity::Success, "Local SBML model imported.");
                }
            }
            Err(err) if is_current_session(ctx, &base) => {
                log_failure(ctx.log, "Model import failed", err);
            }
            Err(_) => {}
        }
        ctx.importing.set(false);
    });
}

fn post_review(decision: Value, ctx: Ctx) {
    let Some(base) = ctx.document.get_untracked() else { return; };
    if base.get("run_id").is_none() {
        return;
    }
    if species_annotation::active(&base) || ctx.run_request.get_untracked() {
        ctx.log.write(Severity::Warning, "Wait for species annotation to finish before reviewing results.");
        return;
    }
    spawn_local(async move {
        let body = JsValue::from_str(&decision.to_string());
        match fetch_json("POST", "/api/review", Some((&body, "application/json")), Some(&base)).await {
            Ok(value) => {
                if !is_current_session(ctx, &base) || value["session"]["id"] != base["session"]["id"] {
                    return;
                }
                let previous = ctx.document.with_untracked(|doc| {
                    doc.as_ref().and_then(|doc| doc["review_decisions"].as_array()).map_or(0, Vec::len)
                });
                let messages: Vec<_> = value["review_decisions"].as_array().into_iter()
                    .flatten().skip(previous).map(review_message).collect();
                if apply_snapshot(ctx, value) {
                    for message in messages {
                        ctx.log.write(Severity::Success, message);
                    }
                }
            }
            Err(err) if is_current_session(ctx, &base) => {
                log_failure(ctx.log, "Review decision could not be recorded", err);
            }
            Err(_) => {}
        }
    });
}

fn review_message(decision: &Value) -> &'static str {
    match decision["state"].as_str() {
        Some("accepted") => "Recommendation accepted for review.",
        Some("rejected") => "Recommendation rejected.",
        Some("unreviewed") => "Recommendation restored.",
        Some("manually_edited") => match decision["proposed_change"]["operation"].as_str() {
            Some("add") => "Manual annotation addition recorded for review.",
            Some("remove") => "Manual annotation removal recorded for review.",
            _ => "Manual annotation edit recorded for review.",
        },
        _ => "Review decision recorded.",
    }
}

enum RequestError {
    Request,
    Connection,
    Response,
    Http { status: u16, code: String, import_reason: Option<String> },
}

fn log_failure(log: SessionLog, action: &str, error: RequestError) {
    let (severity, reason) = match &error {
        RequestError::Request => (Severity::Error, "The local request could not be prepared."),
        RequestError::Connection => (Severity::Error, "The local bridge could not be reached."),
        RequestError::Response => (Severity::Error, "The local bridge returned an unreadable response."),
        RequestError::Http { status: 409, code, .. } => {
            let reason = if code == "snapshot_conflict" {
                "Session conflict. Review state changed before the request completed. Reload the page and retry."
            } else {
                "The model session is no longer active. Reload the page to reconnect."
            };
            (Severity::Warning, reason)
        }
        RequestError::Http { status: 413, .. } => (Severity::Error, "The request exceeded the bridge size limit."),
        RequestError::Http { status: 403, .. } => (Severity::Error, "The local bridge rejected the request origin."),
        RequestError::Http { import_reason: Some(reason), .. } => (Severity::Error, reason.as_str()),
        RequestError::Http { .. } => (Severity::Error, "The local bridge rejected the request."),
    };
    log.write(severity, format!("{action}. {reason}"));
}

async fn fetch_json(
    method: &str, url: &str, body: Option<(&JsValue, &str)>, base: Option<&Value>,
) -> Result<Value, RequestError> {
    let opts = RequestInit::new();
    opts.set_method(method);
    opts.set_mode(web_sys::RequestMode::SameOrigin);
    if body.is_some() || base.is_some() {
        let headers = Headers::new().map_err(|_| RequestError::Request)?;
        if let Some((body, content_type)) = body {
            opts.set_body(body);
            headers.set("Content-Type", content_type).map_err(|_| RequestError::Request)?;
        }
        if let Some(document) = base {
            let session = &document["session"];
            headers.set("X-Model-Session", &text(session, "id")).map_err(|_| RequestError::Request)?;
            headers.set("X-Model-Snapshot", &session["snapshot"].to_string()).map_err(|_| RequestError::Request)?;
        }
        opts.set_headers(&headers);
    }
    let request = Request::new_with_str_and_init(url, &opts).map_err(|_| RequestError::Request)?;
    let window = web_sys::window().ok_or(RequestError::Request)?;
    let response_value = JsFuture::from(window.fetch_with_request(&request))
        .await
        .map_err(|_| RequestError::Connection)?;
    let response: Response = response_value
        .dyn_into()
        .map_err(|_| RequestError::Response)?;
    let text_value = JsFuture::from(response.text().map_err(|_| RequestError::Response)?)
        .await
        .map_err(|_| RequestError::Response)?;
    let response_text = text_value.as_string().ok_or(RequestError::Response)?;
    let payload = serde_json::from_str::<Value>(&response_text);
    if !response.ok() {
        let fields = payload.unwrap_or(Value::Null);
        return Err(RequestError::Http {
            status: response.status(),
            code: text(&fields, "code"),
            import_reason: fields["import_reason"].as_str()
                .or_else(|| fields["species_reason"].as_str()).map(str::to_owned),
        });
    }
    payload.map_err(|_| RequestError::Response)
}

fn check_link(label: String, url: Option<String>) -> AnyView {
    match url {
        Some(href) => view! {
            <a href=href target="_blank" rel="noopener noreferrer" on:click=|ev: web_sys::MouseEvent| ev.stop_propagation()>{label}</a>
        }.into_any(),
        None => view! { <span>{label}</span> }.into_any(),
    }
}

fn annotation_name(annotation: &Value) -> String {
    for key in ["label", "term", "resource_uri"] {
        if let Some(value) = annotation.get(key).and_then(Value::as_str).filter(|value| !value.trim().is_empty()) {
            return value.to_owned();
        }
    }
    let namespace = text(annotation, "namespace");
    let accession = text(annotation, "accession");
    if namespace.is_empty() || accession.is_empty() { String::new() } else { format!("{namespace}:{accession}") }
}

fn proposal_name(group: &Value) -> String {
    if let Some(label) = group.get("label").and_then(Value::as_str).filter(|value| !value.is_empty()) {
        return label.to_string();
    }
    if let Some(annotation) = group.get("annotations").and_then(Value::as_array).and_then(|rows| rows.first()) {
        return annotation_name(annotation);
    }
    text(group, "identity")
}

fn proposal_ids(group: &Value) -> AnyView {
    let mut nodes = Vec::new();
    if let Some(annotations) = group.get("annotations").and_then(Value::as_array) {
        for annotation in annotations {
            let term = text(annotation, "term");
            let url = annotation_url(annotation);
            nodes.push(check_link(term, url));
        }
    }
    if let Some(component) = group.get("component_name").and_then(Value::as_str) {
        nodes.push(view! { <span>{format!("component {component}")}</span> }.into_any());
    }
    nodes.into_iter().collect_view().into_any()
}

fn proposal_url(group: &Value) -> Option<String> {
    group
        .get("annotations")
        .and_then(Value::as_array)
        .and_then(|rows| rows.first())
        .and_then(annotation_url)
}

fn annotation_url(annotation: &Value) -> Option<String> {
    if let Some(uri) = annotation.get("resource_uri").and_then(Value::as_str).filter(|value| !value.is_empty()) {
        let lower = uri.to_ascii_lowercase();
        return (lower.starts_with("https://") || lower.starts_with("http://"))
            .then(|| uri.to_string());
    }
    identifiers_org_url(
        annotation.get("namespace").and_then(Value::as_str),
        annotation.get("accession").and_then(Value::as_str),
        annotation.get("term").and_then(Value::as_str),
    )
}

fn identifiers_org_url(namespace: Option<&str>, accession: Option<&str>, term: Option<&str>) -> Option<String> {
    let mut ns = namespace.unwrap_or("").trim().to_string();
    let mut acc = accession.unwrap_or("").trim().to_string();
    if (ns.is_empty() || acc.is_empty()) && term.unwrap_or("").contains(':') {
        let value = term.unwrap_or("");
        if let Some((left, right)) = value.split_once(':') {
            ns = left.trim().to_string();
            acc = right.trim().to_string();
        }
    }
    if ns.is_empty() || acc.is_empty() {
        return None;
    }
    let prefix = match ns.to_ascii_uppercase().as_str() {
        "CHEBI" => "CHEBI",
        "UNIPROT" => "uniprot",
        "NCBI" | "NCBIGENE" => "ncbigene",
        "GO" => "GO",
        "RHEA" => "RHEA",
        "PUBMED" => "pubmed",
        "KEGG" => {
            if acc.to_ascii_uppercase().starts_with('R') {
                "kegg.reaction"
            } else {
                "kegg.compound"
            }
        }
        _ => return None,
    };
    Some(format!("https://identifiers.org/{prefix}:{acc}"))
}

fn elements_of(document: &Value, kind: &str) -> Vec<Value> {
    document
        .get("elements")
        .and_then(Value::as_array)
        .map(|elements| {
            elements
                .iter()
                .filter(|element| text(&element["identity"], "element_kind") == kind)
                .cloned()
                .collect()
        })
        .unwrap_or_default()
}

fn find_element<'a>(document: &'a Value, kind: &str, sid: &str) -> Option<&'a Value> {
    document.get("elements")?.as_array()?.iter().find(|element| {
        text(&element["identity"], "element_kind") == kind && text(&element["identity"], "sid") == sid
    })
}

fn annotation_list(value: Option<&Value>, link_resources: bool) -> AnyView {
    let Some(Value::Array(items)) = value else {
        return ().into_any();
    };
    if items.is_empty() {
        return ().into_any();
    }
    view! {
        <ul class="terms">
            {items.iter().map(|annotation| {
                let url = link_resources.then(|| annotation_url(annotation)).flatten();
                view! { <li>{check_link(annotation_text(annotation), url)}</li> }
            }).collect_view()}
        </ul>
    }
    .into_any()
}

fn annotation_text(annotation: &Value) -> String {
    let mut parts = Vec::new();
    if let Some(label) = annotation.get("label").and_then(Value::as_str) {
        parts.push(label.to_string());
    }
    parts.push(text(annotation, "term"));
    if let Some(qualifier) = annotation.get("qualifier").and_then(Value::as_str) {
        let family = if annotation["qualifier_kind"].as_str() == Some("model") { "bqmodel:" } else { "" };
        parts.push(format!("qualifier {family}{qualifier}"));
    }
    let scope = annotation.get("scope").and_then(Value::as_str).unwrap_or("whole_entity");
    parts.push(format!("scope {scope}"));
    if let Some(component) = annotation.get("component_id").and_then(Value::as_str) {
        let name = annotation.get("component_name").and_then(Value::as_str).unwrap_or(component);
        parts.push(format!("component {name} ({component})"));
    }
    parts.join(" · ")
}

fn score_line(group: &Value) -> AnyView {
    let mut parts = Vec::new();
    if let Some(score) = group.get("retrieval_score") {
        parts.push(format!("retrieval score {score}"));
    }
    if let Some(score) = group.get("provider_confidence") {
        parts.push(format!("provider confidence {score}"));
    }
    if parts.is_empty() {
        if let Some(annotations) = group.get("annotations").and_then(Value::as_array) {
            for annotation in annotations {
                if let Some(score) = annotation.get("retrieval_score") {
                    let label = format!("retrieval score {score}");
                    if !parts.contains(&label) {
                        parts.push(label);
                    }
                }
                if let Some(score) = annotation.get("provider_confidence") {
                    let label = format!("provider confidence {score}");
                    if !parts.contains(&label) {
                        parts.push(label);
                    }
                }
            }
        }
    }
    if parts.is_empty() {
        ().into_any()
    } else {
        view! { <p class="muted">{parts.join(" · ")}</p> }.into_any()
    }
}

fn candidate_evidence(item: &Value, group: &Value) -> AnyView {
    let mut notes = Vec::new();
    if let Some(reason) = group.get("identity_reason").and_then(Value::as_str) {
        notes.push(reason.to_string());
    }
    if let Some(summary) = group.get("reasoning_summary").and_then(Value::as_str) {
        notes.push(summary.to_string());
    }
    let terms: Vec<String> = group
        .get("annotations")
        .and_then(Value::as_array)
        .map(|rows| rows.iter().map(|row| text(row, "term")).collect())
        .unwrap_or_default();
    if let Some(evidence) = item.get("engine_result").and_then(|engine| engine.get("evidence")).and_then(Value::as_array) {
        for row in evidence {
            let kegg = text(row, "kegg_id");
            if terms.iter().any(|term| term == &kegg || term == &format!("KEGG:{kegg}")) {
                let name = row.get("name").and_then(Value::as_str).unwrap_or("");
                let score = row.get("fused_score").map(|value| format!(" · retrieval score {value}")).unwrap_or_default();
                notes.push(format!("{kegg} {name}{score}"));
            }
        }
    }
    if notes.is_empty() {
        if let Some(comments) = item.get("engine_result").and_then(|engine| engine.get("comments")).and_then(Value::as_array) {
            for comment in comments.iter().take(2) {
                if let Some(text) = comment.as_str() {
                    notes.push(text.to_string());
                }
            }
        }
    }
    if let Some(error) = item.get("engine_result").and_then(|engine| engine.get("error")).and_then(Value::as_str) {
        notes.push(error.to_string());
    }
    if notes.is_empty() {
        ().into_any()
    } else {
        view! {
            <ul class="evidence">
                {notes.into_iter().map(|note| view! { <li>{note}</li> }).collect_view()}
            </ul>
        }
        .into_any()
    }
}

fn engine_status(item: &Value) -> String {
    item.get("engine_result")
        .and_then(|engine| engine.get("status"))
        .and_then(Value::as_str)
        .unwrap_or("unavailable")
        .to_string()
}

fn status_label(status: &str) -> &'static str {
    match status {
        "recommendation_available" => "Recommendation available",
        "abstention" => "Abstention",
        "no_candidate" => "No candidate",
        "structural_exclusion" => "Structural exclusion",
        "technical_failure" => "Technical failure",
        "unavailable" => "Unavailable result",
        "unsupported" => "Unsupported status",
        _ => "Unavailable result",
    }
}

fn category_class(category: &str) -> &'static str {
    match category {
        "identified" => "done",
        "suggested" => "high",
        "abstained" => "abstained",
        "excluded" => "excluded",
        "not_run" => "not-run",
        "error" => "error",
        _ => "",
    }
}

fn category_label(category: &str) -> &'static str {
    match category {
        "identified" => "Identified",
        "suggested" => "Suggested",
        "abstained" => "Abstained",
        "no_candidate" => "No candidate",
        "excluded" => "Excluded",
        "not_run" => "Not run",
        _ => "Error",
    }
}

fn display_name(item: &Value) -> String {
    item.get("display_name")
        .and_then(Value::as_str)
        .map(ToOwned::to_owned)
        .unwrap_or_else(|| text(&item["identity"], "sid"))
}

fn text(value: &Value, key: &str) -> String {
    value
        .get(key)
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string()
}
