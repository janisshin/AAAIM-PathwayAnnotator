//! Saved-output AAAIM annotation review prototype.
//!
//! Presentation patterns are adapted from PathwayAnnotator
//! `crates/annot-app/src/views.rs` at revision
//! `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`. Native session, pack and
//! inference behavior is replaced by the AAAIM interchange contract.

use leptos::prelude::*;
use serde_json::{json, Value};
use wasm_bindgen::JsCast;
use wasm_bindgen_futures::{spawn_local, JsFuture};
use web_sys::{Headers, Request, RequestInit, Response};

fn main() {
    console_error_panic_hook::set_once();
    leptos::mount::mount_to_body(App);
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Tab {
    Species,
    Reactions,
}

#[component]
fn App() -> impl IntoView {
    let document = RwSignal::new(None::<Value>);
    let error = RwSignal::new(None::<String>);
    let message = RwSignal::new(None::<String>);
    let tab = RwSignal::new(Tab::Species);
    let selected = RwSignal::new(None::<(String, String)>);
    let loading = RwSignal::new(true);

    Effect::new(move |_| {
        spawn_local(async move {
            match fetch_json("GET", "/api/contract", None).await {
                Ok(value) => {
                    document.set(Some(value));
                    error.set(None);
                }
                Err(err) => error.set(Some(err)),
            }
            loading.set(false);
        });
    });

    view! {
        <header class="top">
            <h1>"AAAIM review prototype"</h1>
            <span class="file">"Saved-output review · synthetic fixtures"</span>
        </header>
        <main>
            <p class="notice">
                "This prototype displays synthetic saved AAAIM interchange results. "
                "It does not run AAAIM or PathwayAnnotator inference, and it does not "
                "apply or export SBML annotations."
            </p>
            <Show when=move || loading.get()>
                <p class="loading">"Loading saved interchange results…"</p>
            </Show>
            {move || error.get().map(|err| view! { <p class="error">{err}</p> })}
            <Show when=move || document.get().is_some()>
                <Overview document=document/>
                <nav class="tabs" role="tablist">
                    <button
                        role="tab"
                        class="tab"
                        class:active=move || tab.get() == Tab::Species
                        on:click=move |_| {
                            tab.set(Tab::Species);
                            selected.set(None);
                        }
                    >
                        "Species"
                    </button>
                    <button
                        role="tab"
                        class="tab"
                        class:active=move || tab.get() == Tab::Reactions
                        on:click=move |_| {
                            tab.set(Tab::Reactions);
                            selected.set(None);
                        }
                    >
                        "Reactions"
                    </button>
                </nav>
                <ItemList document=document tab=tab selected=selected message=message error=error/>
            </Show>
            {move || message.get().map(|text| view! {
                <div class="message" role="status">{text}</div>
            })}
        </main>
    }
}

#[component]
fn Overview(document: RwSignal<Option<Value>>) -> impl IntoView {
    view! {
        <section class="overview">
            <div>
                <b>"Model"</b>
                <p class="muted">
                    {move || {
                        document.get().map(|doc| {
                            format!(
                                "{} · revision {} · run {}",
                                text(&doc, "model_id"),
                                text(&doc, "model_revision"),
                                text(&doc, "run_id")
                            )
                        }).unwrap_or_default()
                    }}
                </p>
            </div>
            <div>
                <b>"Saved results"</b>
                <p class="muted">
                    {move || {
                        document.get().map(|doc| {
                            format!(
                                "Contract {} · {} species · {} reactions",
                                text(&doc, "contract_version"),
                                elements_of(&doc, "species").len(),
                                elements_of(&doc, "reaction").len()
                            )
                        }).unwrap_or_default()
                    }}
                </p>
            </div>
        </section>
    }
}

#[component]
fn ItemList(
    document: RwSignal<Option<Value>>,
    tab: RwSignal<Tab>,
    selected: RwSignal<Option<(String, String)>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) -> impl IntoView {
    let items = move || {
        document.get().map(|doc| {
            let kind = if tab.get() == Tab::Species { "species" } else { "reaction" };
            elements_of(&doc, kind)
        }).unwrap_or_default()
    };
    view! {
        <ul class="items">
            <For
                each=items
                key=|item| format!("{}:{}", text(&item["identity"], "element_kind"), text(&item["identity"], "sid"))
                children=move |item| {
                    view! {
                        <Item
                            item=item
                            document=document
                            selected=selected
                            message=message
                            error=error
                        />
                    }
                }
            />
        </ul>
    }
}

#[component]
fn Item(
    item: Value,
    document: RwSignal<Option<Value>>,
    selected: RwSignal<Option<(String, String)>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) -> impl IntoView {
    let kind = text(&item["identity"], "element_kind");
    let sid = text(&item["identity"], "sid");
    let status = engine_status(&item);
    let status_class = status_dot(&status);
    let review = latest_review(document.get().as_ref(), &kind, &sid);
    let is_reaction = kind == "reaction";
    let kind_row = kind.clone();
    let sid_row = sid.clone();
    let kind_aria = kind.clone();
    let sid_aria = sid.clone();
    let kind_label = kind.clone();
    let sid_label = sid.clone();
    let kind_show = kind.clone();
    let sid_show = sid.clone();
    let kind_btn = kind.clone();
    let sid_btn = sid.clone();
    let kind_open = kind.clone();
    let sid_open = sid.clone();
    let kind_details = kind.clone();
    let sid_details = sid.clone();
    view! {
        <li class="item" class:open=move || selected.get() == Some((kind_open.clone(), sid_open.clone()))>
            <div class="row" on:click=move |_| {
                selected.update(|current| {
                    let next = (kind_row.clone(), sid_row.clone());
                    *current = if current.as_ref() == Some(&next) { None } else { Some(next) };
                });
            }>
                <span class=format!("dot {status_class}")></span>
                <span class="name">{display_name(&item)}</span>
                <span class="id">{sid.clone()}</span>
                <span class="what">
                    {status_label(&status)}
                    {review.clone().map(|state| view! { <span class="badge">{state}</span> })}
                </span>
                <button
                    class="disclose"
                    aria-expanded=move || {
                        (selected.get() == Some((kind_aria.clone(), sid_aria.clone()))).to_string()
                    }
                    on:click=move |ev| {
                        ev.stop_propagation();
                        selected.update(|current| {
                            let next = (kind_btn.clone(), sid_btn.clone());
                            *current = if current.as_ref() == Some(&next) { None } else { Some(next) };
                        });
                    }
                >
                    {move || {
                        if selected.get() == Some((kind_label.clone(), sid_label.clone())) {
                            "Hide"
                        } else {
                            "Details"
                        }
                    }}
                </button>
            </div>
            {is_reaction.then(|| view! { <Equation item=item.clone() document=document/> })}
            <Show when=move || selected.get() == Some((kind_show.clone(), sid_show.clone()))>
                <Details
                    kind=kind_details.clone()
                    sid=sid_details.clone()
                    document=document
                    message=message
                    error=error
                />
            </Show>
        </li>
    }
}

#[component]
fn Equation(item: Value, document: RwSignal<Option<Value>>) -> impl IntoView {
    let participants = item.get("participants").cloned().unwrap_or(json!({}));
    let reversible = item.get("reversible").and_then(Value::as_bool).unwrap_or(false);
    let names = document.get().map(|doc| species_names(&doc)).unwrap_or_default();
    view! {
        <div class="equation">
            {side_chips(&participants, "reactants", &names)}
            <span class="arrow">{if reversible { " ⇌ " } else { " → " }}</span>
            {side_chips(&participants, "products", &names)}
        </div>
    }
}

#[component]
fn Details(
    kind: String,
    sid: String,
    document: RwSignal<Option<Value>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) -> impl IntoView {
    let add_term = RwSignal::new(String::new());
    let add_qualifier = RwSignal::new("is".to_string());
    let add_scope = RwSignal::new("whole_entity".to_string());
    let add_component = RwSignal::new(String::new());
    let edit_operation = RwSignal::new("add".to_string());

    let current = {
        let kind = kind.clone();
        let sid = sid.clone();
        move || {
            document.get().and_then(|doc| find_element(&doc, &kind, &sid).cloned())
        }
    };

    view! {
        <div class="details">
            {move || current().map(|item| {
                let identity = item["identity"].clone();
                let status = engine_status(&item);
                let classification = item.get("entity_classification").and_then(Value::as_str).unwrap_or("unspecified");
                view! {
                    <p>
                        <b>{display_name(&item)}</b>
                        " · SId "
                        <code>{text(&identity, "sid")}</code>
                        {if kind == "species" {
                            format!(" · {classification}")
                        } else {
                            String::new()
                        }}
                    </p>
                    <p>
                        <span class="status-pill">{status_label(&status)}</span>
                        {item.get("engine_result").and_then(|engine| engine.get("source_status")).and_then(Value::as_str).map(|source| {
                            view! { <span class="muted">{format!(" · source status {source}")}</span> }
                        })}
                    </p>
                    {status_note(&status)}
                    <h4>"Existing annotations"</h4>
                    {annotation_list(item.get("existing_annotations"))}
                    <h4>"Review state"</h4>
                    {review_panel(document.get().as_ref(), &kind, &sid)}
                    <h4>"AAAIM recommendations"</h4>
                    {proposal_list(
                        item.get("engine_result").and_then(|engine| engine.get("recommendations")),
                        true,
                        &item,
                        document,
                        message,
                        error,
                    )}
                    <h4>"Alternative candidates"</h4>
                    {proposal_list(
                        item.get("engine_result").and_then(|engine| engine.get("alternatives")),
                        false,
                        &item,
                        document,
                        message,
                        error,
                    )}
                    {evidence_panel(item.get("engine_result"))}
                    {provenance_panel(&item)}
                    <h4>"Manual annotation edit"</h4>
                    <p class="muted">
                        "Manual edits are explicit user decisions. They do not change the original engine recommendations or existing model annotations in this prototype."
                    </p>
                    <div class="annotation">
                        <div class="add-term">
                            <select
                                on:change=move |ev| edit_operation.set(event_target_value(&ev))
                            >
                                <option value="add">"Add"</option>
                                <option value="remove">"Remove"</option>
                                <option value="replace">"Replace"</option>
                            </select>
                            <input
                                placeholder="Namespace:accession"
                                prop:value=move || add_term.get()
                                on:input=move |ev| add_term.set(event_target_value(&ev))
                            />
                            <input
                                placeholder="Qualifier"
                                prop:value=move || add_qualifier.get()
                                on:input=move |ev| add_qualifier.set(event_target_value(&ev))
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
                            <button
                                class="primary"
                                on:click={
                                    let item = item.clone();
                                    move |_| {
                                        submit_manual_edit(
                                            &item,
                                            &edit_operation.get(),
                                            &add_term.get(),
                                            &add_qualifier.get(),
                                            &add_scope.get(),
                                            &add_component.get(),
                                            document,
                                            message,
                                            error,
                                        );
                                    }
                                }
                            >
                                "Record manual edit"
                            </button>
                        </div>
                    </div>
                }
            })}
        </div>
    }
}

fn proposal_list(
    groups: Option<&Value>,
    recommended: bool,
    item: &Value,
    document: RwSignal<Option<Value>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) -> AnyView {
    let Some(Value::Array(groups)) = groups else {
        return view! { <p class="muted">"None supplied."</p> }.into_any();
    };
    if groups.is_empty() {
        return view! { <p class="muted">"None supplied."</p> }.into_any();
    }
    groups
        .iter()
        .enumerate()
        .map(|(index, group)| {
            let proposal_id = text(group, "proposal_id");
            let accepted = proposal_accepted(document.get().as_ref(), item, &proposal_id);
            view! {
                <div class="cand" class:is-accepted=accepted>
                    <div class="cand-head">
                        <span class="rank">{index + 1}</span>
                        <span>{proposal_title(group)}</span>
                        <span class="ids">{proposal_meta(group)}</span>
                        <span class="cand-actions">
                            {if accepted {
                                view! { <span class="accepted">"Accepted"</span> }.into_any()
                            } else {
                                view! {
                                    <button
                                        class="accept"
                                        on:click={
                                            let item = item.clone();
                                            let proposal_id = proposal_id.clone();
                                            move |_| submit_engine_review(
                                                &item,
                                                &proposal_id,
                                                "accepted",
                                                document,
                                                message,
                                                error,
                                            )
                                        }
                                    >
                                        {if recommended { "Accept" } else { "Accept alternative" }}
                                    </button>
                                    <button
                                        class="reject"
                                        on:click={
                                            let item = item.clone();
                                            let proposal_id = proposal_id.clone();
                                            move |_| submit_engine_review(
                                                &item,
                                                &proposal_id,
                                                "rejected",
                                                document,
                                                message,
                                                error,
                                            )
                                        }
                                    >
                                        "Reject"
                                    </button>
                                }.into_any()
                            }}
                        </span>
                    </div>
                    {annotation_list(group.get("annotations"))}
                    {score_line(group)}
                </div>
            }
        })
        .collect_view()
        .into_any()
}

fn submit_engine_review(
    item: &Value,
    proposal_id: &str,
    state: &str,
    document: RwSignal<Option<Value>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) {
    let identity = item["identity"].clone();
    let revision = text(&identity, "model_revision");
    let Some(doc) = document.get() else { return };
    let decision = json!({
        "decision_id": format!("rev-{}-{}-{}", text(&identity, "sid"), state, js_sys::Date::now() as u64),
        "proposal_id": proposal_id,
        "element": identity,
        "model_revision": revision,
        "run_id": text(&doc, "run_id"),
        "state": state,
        "origin": "user_review",
    });
    post_review(decision, document, message, error);
}

fn submit_manual_edit(
    item: &Value,
    operation: &str,
    term: &str,
    qualifier: &str,
    scope: &str,
    component_id: &str,
    document: RwSignal<Option<Value>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) {
    let term = term.trim();
    if term.is_empty() {
        error.set(Some("Manual edits require an annotation term.".into()));
        return;
    }
    let identity = item["identity"].clone();
    let Some(doc) = document.get() else { return };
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
            error.set(Some("Component-scope edits require a component id.".into()));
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
    post_review(decision, document, message, error);
}

fn post_review(
    decision: Value,
    document: RwSignal<Option<Value>>,
    message: RwSignal<Option<String>>,
    error: RwSignal<Option<String>>,
) {
    spawn_local(async move {
        match fetch_json("POST", "/api/review", Some(decision.to_string())).await {
            Ok(value) => {
                document.set(Some(value));
                error.set(None);
                message.set(Some("Review decision recorded. Engine recommendations and existing annotations were left unchanged.".into()));
            }
            Err(err) => error.set(Some(err)),
        }
    });
}

async fn fetch_json(method: &str, url: &str, body: Option<String>) -> Result<Value, String> {
    let opts = RequestInit::new();
    opts.set_method(method);
    opts.set_mode(web_sys::RequestMode::SameOrigin);
    if let Some(body) = body {
        opts.set_body(&wasm_bindgen::JsValue::from_str(&body));
        let headers = Headers::new().map_err(|err| format!("{err:?}"))?;
        headers
            .set("Content-Type", "application/json")
            .map_err(|err| format!("{err:?}"))?;
        opts.set_headers(&headers);
    }
    let request = Request::new_with_str_and_init(url, &opts).map_err(|err| format!("{err:?}"))?;
    let window = web_sys::window().ok_or_else(|| "browser window is unavailable".to_string())?;
    let response_value = JsFuture::from(window.fetch_with_request(&request))
        .await
        .map_err(|err| format!("{err:?}"))?;
    let response: Response = response_value
        .dyn_into()
        .map_err(|_| "response conversion failed".to_string())?;
    let text_value = JsFuture::from(response.text().map_err(|err| format!("{err:?}"))?)
        .await
        .map_err(|err| format!("{err:?}"))?;
    let text = text_value
        .as_string()
        .ok_or_else(|| "response text was not a string".to_string())?;
    let payload: Value = serde_json::from_str(&text).map_err(|err| err.to_string())?;
    if !response.ok() {
        let message = payload
            .get("error")
            .and_then(Value::as_str)
            .unwrap_or("request failed");
        return Err(message.to_string());
    }
    Ok(payload)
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

fn species_names(document: &Value) -> Vec<(String, String)> {
    elements_of(document, "species")
        .into_iter()
        .map(|item| (text(&item["identity"], "sid"), display_name(&item)))
        .collect()
}

fn side_chips(participants: &Value, role: &str, names: &[(String, String)]) -> AnyView {
    let items = participants.get(role).and_then(Value::as_array).cloned().unwrap_or_default();
    items
        .into_iter()
        .enumerate()
        .map(|(index, participant)| {
            let sid = text(&participant, "sid");
            let stoich = participant.get("stoichiometry").and_then(Value::as_f64).unwrap_or(1.0);
            let name = names
                .iter()
                .find(|(item_sid, _)| item_sid == &sid)
                .map(|(_, name)| name.clone())
                .unwrap_or_else(|| sid.clone());
            let label = if (stoich - 1.0).abs() < f64::EPSILON {
                name
            } else {
                format!("{stoich} {name}")
            };
            view! {
                <span class="chip">{label}</span>
                {(index + 1 < participants.get(role).and_then(Value::as_array).map(|v| v.len()).unwrap_or(0)).then_some(" + ")}
            }
        })
        .collect_view()
        .into_any()
}

fn annotation_list(value: Option<&Value>) -> AnyView {
    let Some(Value::Array(items)) = value else {
        return view! { <p class="muted">"None."</p> }.into_any();
    };
    if items.is_empty() {
        return view! { <p class="muted">"None."</p> }.into_any();
    }
    view! {
        <ul class="terms">
            {items.iter().map(|annotation| {
                view! { <li>{annotation_text(annotation)}</li> }
            }).collect_view()}
        </ul>
    }
    .into_any()
}

fn annotation_text(annotation: &Value) -> String {
    let mut parts = vec![text(annotation, "term")];
    if let Some(label) = annotation.get("label").and_then(Value::as_str) {
        parts.push(label.to_string());
    }
    if let Some(qualifier) = annotation.get("qualifier").and_then(Value::as_str) {
        parts.push(format!("qualifier {qualifier}"));
    }
    let scope = annotation.get("scope").and_then(Value::as_str).unwrap_or("whole_entity");
    parts.push(format!("scope {scope}"));
    if let Some(component) = annotation.get("component_id").and_then(Value::as_str) {
        let name = annotation.get("component_name").and_then(Value::as_str).unwrap_or(component);
        parts.push(format!("component {name} ({component})"));
    }
    if let Some(score) = annotation.get("retrieval_score") {
        parts.push(format!("retrieval score {score}"));
    }
    parts.join(" · ")
}

fn proposal_title(group: &Value) -> String {
    if let Some(identity) = group.get("identity").and_then(Value::as_str) {
        return identity.to_string();
    }
    group
        .get("annotations")
        .and_then(Value::as_array)
        .and_then(|items| items.first())
        .map(|annotation| text(annotation, "term"))
        .unwrap_or_else(|| "candidate".into())
}

fn proposal_meta(group: &Value) -> String {
    let mut parts = Vec::new();
    if let Some(rank) = group.get("identity_rank") {
        parts.push(format!("identity rank {rank}"));
    }
    if let Some(scope) = group.get("scope").and_then(Value::as_str) {
        parts.push(format!("scope {scope}"));
    }
    if let Some(component) = group.get("component_id").and_then(Value::as_str) {
        let name = group.get("component_name").and_then(Value::as_str).unwrap_or(component);
        let kind = group.get("component_type").and_then(Value::as_str).unwrap_or("component");
        parts.push(format!("{kind} {name} ({component})"));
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
        view! { <p class="muted">"No score supplied."</p> }.into_any()
    } else {
        view! { <p class="muted">{parts.join(" · ")}</p> }.into_any()
    }
}

fn evidence_panel(engine: Option<&Value>) -> AnyView {
    let Some(engine) = engine else {
        return ().into_any();
    };
    let evidence = engine.get("evidence").and_then(Value::as_array);
    let comments = engine.get("comments").and_then(Value::as_array);
    view! {
        <h4>"Evidence and comments"</h4>
        {match evidence {
            Some(rows) if !rows.is_empty() => view! {
                <ul class="evidence">
                    {rows.iter().map(|row| {
                        let kegg = text(row, "kegg_id");
                        let name = row.get("name").and_then(Value::as_str).unwrap_or("");
                        let score = row.get("fused_score").map(|value| format!(" · retrieval score {value}")).unwrap_or_default();
                        view! { <li>{format!("{kegg} {name}{score}")}</li> }
                    }).collect_view()}
                </ul>
            }.into_any(),
            _ => view! { <p class="muted">"No retrieval evidence supplied."</p> }.into_any(),
        }}
        {match comments {
            Some(rows) if !rows.is_empty() => view! {
                <ul class="evidence">
                    {rows.iter().map(|row| view! { <li>{row.as_str().unwrap_or("").to_string()}</li> }).collect_view()}
                </ul>
            }.into_any(),
            _ => ().into_any(),
        }}
        {engine.get("error").and_then(Value::as_str).map(|error| view! { <p class="error">{error.to_string()}</p> })}
        {engine.get("exclusion_reason").and_then(Value::as_str).map(|reason| view! { <p class="muted">{reason.to_string()}</p> })}
        {engine.get("identity_reason").and_then(Value::as_str).map(|reason| view! { <p class="muted">{reason.to_string()}</p> })}
    }
    .into_any()
}

fn provenance_panel(item: &Value) -> AnyView {
    let provenance = item.get("engine_result").and_then(|engine| engine.get("provenance"));
    match provenance {
        Some(value) if !value.is_null() && value != &json!({}) => {
            view! {
                <h4>"Provenance"</h4>
                <p class="muted">{value.to_string()}</p>
            }
            .into_any()
        }
        _ => view! {
            <h4>"Provenance"</h4>
            <p class="muted">"No additional provenance supplied."</p>
        }
        .into_any(),
    }
}

fn review_panel(document: Option<&Value>, kind: &str, sid: &str) -> AnyView {
    let Some(document) = document else {
        return view! { <p class="muted">"Unreviewed."</p> }.into_any();
    };
    let decisions: Vec<&Value> = document
        .get("review_decisions")
        .and_then(Value::as_array)
        .map(|items| {
            items
                .iter()
                .filter(|decision| {
                    text(&decision["element"], "element_kind") == kind
                        && text(&decision["element"], "sid") == sid
                        && decision.get("revision_status").and_then(Value::as_str) == Some("current")
                })
                .collect()
        })
        .unwrap_or_default();
    if decisions.is_empty() {
        return view! { <p class="muted">"Unreviewed."</p> }.into_any();
    }
    view! {
        <ul class="terms">
            {decisions.into_iter().map(|decision| {
                let state = text(decision, "state");
                let origin = text(decision, "origin");
                let proposal = decision.get("proposal_id").and_then(Value::as_str).unwrap_or("manual");
                view! { <li>{format!("{state} · {origin} · {proposal}")}</li> }
            }).collect_view()}
        </ul>
    }
    .into_any()
}

fn latest_review(document: Option<&Value>, kind: &str, sid: &str) -> Option<String> {
    let document = document?;
    document
        .get("review_decisions")?
        .as_array()?
        .iter()
        .rev()
        .find(|decision| {
            text(&decision["element"], "element_kind") == kind
                && text(&decision["element"], "sid") == sid
                && decision.get("revision_status").and_then(Value::as_str) == Some("current")
        })
        .map(|decision| text(decision, "state"))
}

fn proposal_accepted(document: Option<&Value>, item: &Value, proposal_id: &str) -> bool {
    let Some(document) = document else { return false };
    let sid = text(&item["identity"], "sid");
    let kind = text(&item["identity"], "element_kind");
    document
        .get("review_decisions")
        .and_then(Value::as_array)
        .map(|items| {
            items.iter().any(|decision| {
                text(&decision["element"], "sid") == sid
                    && text(&decision["element"], "element_kind") == kind
                    && decision.get("proposal_id").and_then(Value::as_str) == Some(proposal_id)
                    && decision.get("state").and_then(Value::as_str) == Some("accepted")
                    && decision.get("revision_status").and_then(Value::as_str) == Some("current")
            })
        })
        .unwrap_or(false)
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

fn status_note(status: &str) -> AnyView {
    match status {
        "abstention" => view! { <p class="muted">"The engine abstained. This is not a successful annotation."</p> }.into_any(),
        "structural_exclusion" => view! { <p class="muted">"This element was structurally excluded. This is not a successful annotation."</p> }.into_any(),
        "no_candidate" => view! { <p class="muted">"No candidate was returned."</p> }.into_any(),
        "technical_failure" => view! { <p class="muted">"Annotation failed technically. No recommendation is available."</p> }.into_any(),
        "unavailable" => view! { <p class="muted">"No saved result is available for this element."</p> }.into_any(),
        _ => ().into_any(),
    }
}

fn status_dot(status: &str) -> &'static str {
    match status {
        "recommendation_available" => "high",
        "abstention" | "technical_failure" => "uncertain",
        _ => "",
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
