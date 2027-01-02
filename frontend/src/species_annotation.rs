//! Configuration and polling for the bridge-owned species annotation run.

use std::time::Duration;

use leptos::prelude::*;
use serde_json::{json, Value};
use wasm_bindgen::JsValue;
use wasm_bindgen_futures::spawn_local;

use super::{apply_snapshot, fetch_json, imported_model, is_current_session, log_failure, text, Ctx, RequestError};
use super::session_log::{SessionLog, Severity};

// Development-only maintainer snapshot. Remove this default before public release.
const DEVELOPMENT_LOCAL_MODEL_DIRECTORY: &str = r"C:\Users\janis\Documents\software_projects\janisshin\AAAIM\benchmark\phase3\metabolm_grounded_comparison\_hf_cache\hub\models--Qwen--Qwen3-4B-Instruct-2507\snapshots\cdbee75f17c01a7cc42f958dc650907174af0554";

#[derive(Clone, Copy)]
pub struct Configuration {
    provider: RwSignal<String>,
    model: RwSignal<String>,
    model_dir: RwSignal<String>,
    method: RwSignal<&'static str>,
    browsing: RwSignal<bool>,
}

impl Configuration {
    pub fn new() -> Self {
        Self {
            provider: RwSignal::new(String::new()),
            model: RwSignal::new(String::new()),
            model_dir: RwSignal::new(DEVELOPMENT_LOCAL_MODEL_DIRECTORY.to_owned()),
            method: RwSignal::new("direct"),
            browsing: RwSignal::new(false),
        }
    }
}

fn controls_locked(ctx: Ctx) -> bool {
    ctx.run_request.get() || ctx.importing.get()
        || ctx.document.with(|doc| doc.as_ref().is_some_and(active))
}

fn local_available(document: &Value) -> bool {
    document["session"]["native_local_available"].as_bool() == Some(true)
}

fn browse(ctx: Ctx, config: Configuration) {
    let Some(base) = ctx.document.get_untracked() else { return; };
    config.browsing.set(true);
    spawn_local(async move {
        let body = JsValue::from_str(&json!({"initial": config.model_dir.get_untracked()}).to_string());
        let result = fetch_json("POST", "/api/model-directory", Some((&body, "application/json")), Some(&base)).await;
        if is_current_session(ctx, &base) {
            match result {
                Ok(value) => {
                    if let Some(directory) = value["directory"].as_str() {
                        config.model_dir.set(directory.to_owned());
                    }
                }
                Err(err) => log_failure(ctx.log, "Could not browse for a local model directory", err),
            }
        }
        config.browsing.set(false);
    });
}

fn run(document: &Value) -> &Value {
    &document["session"]["species_run"]
}

pub fn active(document: &Value) -> bool {
    matches!(run(document)["state"].as_str(), Some("running" | "cancelling"))
}

pub fn log_events(log: SessionLog, previous: Option<&Value>, next: &Value) {
    let current = run(next);
    if current["session_id"].as_str().is_none()
        || current["session_id"] != next["session"]["id"]
        || current["fingerprint"] != next["session"]["source_sha256"]
    {
        return;
    }
    let offset = previous.map(run)
        .filter(|prior| prior["id"] == current["id"])
        .and_then(|prior| prior["events"].as_array())
        .map_or(0, Vec::len);
    for event in current["events"].as_array().into_iter().flatten().skip(offset) {
        let severity = match event["severity"].as_str() {
            Some("SUCCESS") => Severity::Success,
            Some("WARNING") => Severity::Warning,
            Some("ERROR") => Severity::Error,
            _ => Severity::Info,
        };
        if let Some(message) = event["message"].as_str() {
            log.write(severity, message);
        }
    }
}

#[component]
fn SpeciesConfig() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let config = expect_context::<Configuration>();
    let Configuration { provider, model, model_dir, method, .. } = config;
    let locked = move || controls_locked(ctx) || config.browsing.get();
    let local_selected = move || provider.get() == "local";
    let available = move || ctx.document.with(|doc| doc.as_ref().is_some_and(local_available));
    view! {
        <Show when=move || ctx.species_config.get()>
                <section id="species-configuration" class="species-config-panel" aria-label="Species annotation configuration">
                    <fieldset class="species-retrieval" disabled=locked>
                        <legend>"Retrieval method"</legend>
                        <label>
                            <input type="radio" name="species-method" value="direct"
                                prop:checked=move || method.get() == "direct" on:change=move |_| method.set("direct")/>
                            <b>"Direct"</b><span class="muted">"Database synonym matching"</span>
                        </label>
                        <label>
                            <input type="radio" name="species-method" value="rag"
                                prop:checked=move || method.get() == "rag" on:change=move |_| method.set("rag")/>
                            <b>"RAG"</b><span class="muted">"Embedding-based candidate retrieval"</span>
                        </label>
                    </fieldset>
                    <label>"LLM provider"
                        <select prop:value=move || provider.get() disabled=locked on:change=move |event| {
                            provider.set(event_target_value(&event));
                            model.set(String::new());
                        }>
                            <option value="">"Choose a provider"</option>
                            <option value="openai">"OpenAI"</option>
                            <option value="openrouter">"OpenRouter"</option>
                            <option value="local">"Local model"</option>
                        </select>
                    </label>
                    <Show when=local_selected>
                        <div class="model-directory">
                            <label>"Local model directory"
                                <input type="text" autocomplete="off" spellcheck="false"
                                    prop:value=move || model_dir.get()
                                    disabled=locked on:input=move |event| model_dir.set(event_target_value(&event))/>
                            </label>
                            <button type="button" disabled=locked on:click=move |_| browse(ctx, config)>"Browse"</button>
                        </div>
                        <p class="muted">"Compute device: CUDA (GPU 0)"<br/>"Quantization: 4-bit NF4"</p>
                        <p class="muted">"The generative LLM runs on this computer."</p>
                        <Show when=move || !available()>
                            <p role="status">"Native local inference is unavailable with the current AAAIM revision."</p>
                        </Show>
                    </Show>
                    <Show when=move || !local_selected()>
                    <label>"Model"
                        <input type="text" maxlength="128" prop:value=move || model.get()
                            placeholder=move || match provider.get().as_str() {
                                "openai" => "gpt-…",
                                "openrouter" => "openrouter/… or meta-llama/…",
                                _ => "Choose a provider first",
                            }
                            disabled=locked on:input=move |event| model.set(event_target_value(&event))/>
                    </label>
                    <p class="muted">{move || {
                        let key = match provider.get().as_str() {
                            "openai" => "OPENAI_API_KEY",
                            "openrouter" => "OPENROUTER_API_KEY",
                            _ => return "Choose a provider to check its credential.".to_owned(),
                        };
                        if ctx.document.with(|doc| doc.as_ref().is_some_and(|doc| {
                            doc["session"]["credentials"][provider.get()].as_bool() == Some(true)
                        })) {
                            format!("{key} is available in the bridge environment.")
                        } else {
                            format!("Set {key} in the bridge environment and restart the bridge.")
                        }
                    }}</p>
                    </Show>
                </section>
        </Show>
    }
}

#[component]
fn Annotate(invalidated: RwSignal<bool>) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let Configuration { provider, model, model_dir, method, browsing } = expect_context::<Configuration>();
    let prerequisite = Memo::new(move |_| {
        if controls_locked(ctx) || invalidated.get() {
            return None;
        }
        if browsing.get() {
            return Some("Finish or cancel the directory picker.".to_owned());
        }
        let selected = provider.get();
        ctx.document.with(|doc| {
            let doc = doc.as_ref()?;
            if method.get() == "rag" {
                let key = if selected == "local" { "local_rag_prerequisite" } else { "rag_prerequisite" };
                if let Some(reason) = doc["session"][key].as_str() {
                    return Some(reason.to_owned());
                }
            }
            match selected.as_str() {
                "local" if !local_available(doc) => Some("Native local inference is unavailable with the current AAAIM revision."),
                "local" if model_dir.with(|directory| directory.trim().is_empty()) => Some("Choose or enter the local model directory."),
                "local" => None,
                "" => Some("Choose an LLM provider in Settings."),
                _ if model.with(|name| name.trim().is_empty()) => Some("Enter the provider’s model name."),
                "openai" if doc["session"]["credentials"]["openai"] != true => Some("Set OPENAI_API_KEY and restart the bridge."),
                "openrouter" if doc["session"]["credentials"]["openrouter"] != true => Some("Set OPENROUTER_API_KEY and restart the bridge."),
                _ => None,
            }.map(str::to_owned)
        })
    });
    view! {
        <div class="species-action">
            <span class="muted" id="species-prerequisite">{move || prerequisite.get()}</span>
            <button type="button" aria-controls="species-configuration"
                aria-expanded=move || ctx.species_config.get().to_string()
                on:click=move |_| ctx.species_config.update(|open| *open = !*open)
            >"Settings"</button>
            <button type="button" aria-describedby="species-prerequisite"
                disabled=move || controls_locked(ctx) || invalidated.get() || prerequisite.get().is_some()
                on:click=move |_| {
                        let provider = provider.get_untracked();
                        let method = method.get_untracked();
                        let Some(base) = ctx.document.get_untracked() else { return; };
                        let replace = base["review_decisions"].as_array().is_some_and(|rows| !rows.is_empty());
                        let replacement = "A successful run replaces the previous species results and discards their review decisions.";
                        let confirm = |prompt: &str| web_sys::window().is_some_and(|window| {
                            window.confirm_with_message(prompt).unwrap_or(false)
                        });
                        if provider == "local" {
                            let directory = model_dir.get_untracked();
                            if directory.trim().is_empty() {
                                ctx.log.write(Severity::Warning, "Enter the local model directory before running species annotation.");
                                return;
                            }
                            if !replace || confirm(replacement) {
                                submit(ctx, base, "/api/species", json!({
                                    "provider": "local", "model_dir": directory.trim(), "method": method,
                                    "replace_review": replace,
                                }), "Could not start species annotation");
                            }
                            return;
                        }
                        let model = model.get_untracked();
                        let name = match provider.as_str() {
                            "openai" => "OpenAI",
                            "openrouter" => "OpenRouter",
                            _ => {
                                ctx.log.write(Severity::Warning, "Choose an LLM provider before running species annotation.");
                                return;
                            }
                        };
                        if model.trim().is_empty() {
                            ctx.log.write(Severity::Warning, "Enter the provider's model name before running species annotation.");
                            return;
                        }
                        let mut prompt = format!("Send model-derived information to {name} for species annotation? Provider charges may apply.");
                        if replace {
                            prompt.push_str("\n\n");
                            prompt.push_str(replacement);
                        }
                        if confirm(&prompt) {
                            submit(ctx, base, "/api/species", json!({
                                "provider": provider, "model": model.trim(), "method": method, "external_confirmed": true,
                                "replace_review": replace,
                            }), "Could not start species annotation");
                        }
                }>"Annotate!"</button>
        </div>
    }
}

#[component]
pub fn SpeciesStatus() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let clock = RwSignal::new(js_sys::Date::now());
    let polling = RwSignal::new(false);
    let warned = RwSignal::new(false);
    let invalidated = RwSignal::new(false);
    if let Ok(timer) = set_interval_with_handle(move || {
        clock.set(js_sys::Date::now());
        let Some(base) = ctx.document.get_untracked() else { return; };
        if !active(&base) || polling.get_untracked() || invalidated.get_untracked() {
            return;
        }
        polling.set(true);
        spawn_local(async move {
            match fetch_json("GET", "/api/species", None, Some(&base)).await {
                Ok(value) if is_current_session(ctx, &base) => {
                    warned.set(false);
                    if value["unchanged"] != true {
                        apply_snapshot(ctx, value);
                    }
                }
                Err(err) if is_current_session(ctx, &base) => {
                    let stale = matches!(&err, RequestError::Http { status: 409, .. });
                    if stale {
                        invalidated.set(true);
                    }
                    if stale || !warned.get_untracked() {
                        warned.set(true);
                        log_failure(ctx.log, "Could not refresh species annotation status", err);
                    }
                }
                _ => {}
            }
            polling.set(false);
        });
    }, Duration::from_millis(700)) {
        on_cleanup(move || timer.clear());
    }

    view! {
        <Show when=move || ctx.document.with(|doc| doc.as_ref().is_some_and(imported_model))>
            <section class="species-status" aria-label="Species annotation status">
            {move || {
                let Some(document) = ctx.document.get() else { return ().into_any(); };
                let current = run(&document);
                let state = current["state"].as_str().unwrap_or("not_run");
                let running = active(&document) && !invalidated.get();
                let label = if invalidated.get() { "Session changed. Reload to reconnect." } else {
                    match state {
                        "running" => "Running",
                        "cancelling" => "Cancelling",
                        "completed" => "Completed",
                        "failed" => "Failed",
                        "cancelled" => "Cancelled",
                        _ => "Not run",
                    }
                };
                let elapsed = current["duration_seconds"].as_f64().or_else(|| {
                    current["started_at_ms"].as_f64().map(|start| (clock.get() - start).max(0.0) / 1000.0)
                }).map(|seconds| {
                    let seconds = seconds as u64;
                    format!("{}:{:02}", seconds / 60, seconds % 60)
                });
                let run_id = text(current, "id");
                view! {
                        <p role="status"><b>"Species annotation"</b>" · "{label}</p>
                        {elapsed.map(|elapsed| view! { <span aria-label="Elapsed time">{elapsed}</span> })}
                        {running.then(|| view! { <progress aria-label="Species annotation in progress"></progress> })}
                        {(running && state == "running").then(|| view! {
                            <button type="button" disabled=move || ctx.run_request.get() on:click=move |_| {
                                submit(ctx, document.clone(), "/api/species/cancel",
                                    json!({"run_id": run_id}), "Could not cancel species annotation");
                            }>"Cancel species annotation"</button>
                        })}
                }.into_any()
            }}
                <Annotate invalidated/>
                <SpeciesProgress invalidated/>
                <SpeciesConfig/>
            </section>
        </Show>
    }
}

#[component]
fn SpeciesProgress(invalidated: RwSignal<bool>) -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    move || {
        let document = ctx.document.get()?;
        let current = run(&document);
        let state = current["state"].as_str()?;
        let method = if current["configuration"]["method"] == "rag" { "RAG" } else { "Direct" };
        let stage = match current["stage"].as_str() {
            Some("preparing_results") => 2,
            Some("workflow") => 1,
            _ => 0,
        };
        let initialization = if current["configuration"]["provider"] == "local" {
            "Initializing local LLM and worker"
        } else {
            "Initializing annotation worker"
        };
        let stages = [
            initialization.to_owned(),
            format!("AAAIM species workflow ({method})"),
            "Preparing annotation results".to_owned(),
        ];
        let connected = !invalidated.get();
        let running = connected && active(&document);
        Some(view! {
            <ol class="species-stages" aria-label="Annotation stages" aria-live="polite">
                {stages.into_iter().enumerate().map(|(index, label)| {
                    let status = if index < stage || state == "completed" {
                        "Completed"
                    } else if index == stage {
                        if !connected { "Status unavailable" } else {
                            match state {
                                "running" => "In progress",
                                "cancelling" => "Stopping",
                                "failed" => "Failed",
                                _ => "Stopped",
                            }
                        }
                    } else if running {
                        "Pending"
                    } else {
                        "Not reached"
                    };
                    view! { <li aria-current=(index == stage && running).then_some("step")>{label}" · "<span>{status}</span></li> }
                }).collect_view()}
            </ol>
        })
    }
}

fn submit(ctx: Ctx, base: Value, path: &'static str, payload: Value, action: &'static str) {
    if ctx.run_request.get_untracked() {
        return;
    }
    ctx.run_request.set(true);
    spawn_local(async move {
        let body = JsValue::from_str(&payload.to_string());
        match fetch_json("POST", path, Some((&body, "application/json")), Some(&base)).await {
            Ok(value) if is_current_session(ctx, &base) => {
                apply_snapshot(ctx, value);
            }
            Err(err) if is_current_session(ctx, &base) => log_failure(ctx.log, action, err),
            _ => {}
        }
        ctx.run_request.set(false);
    });
}
