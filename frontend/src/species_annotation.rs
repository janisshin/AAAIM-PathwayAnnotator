//! Configuration and polling for the bridge-owned species annotation run.

use std::time::Duration;

use leptos::prelude::*;
use serde_json::{json, Value};
use wasm_bindgen::JsValue;
use wasm_bindgen_futures::spawn_local;

use super::{apply_snapshot, fetch_json, imported_model, is_current_session, log_failure, text, Ctx, RequestError};
use super::session_log::{SessionLog, Severity};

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
pub fn SpeciesControls() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    view! {
        <Show when=move || ctx.document.with(|doc| doc.as_ref().is_some_and(imported_model))>
            <button class="link" type="button" aria-controls="species-configuration"
                aria-expanded=move || ctx.species_config.get().to_string()
                on:click=move |_| ctx.species_config.update(|open| *open = !*open)
            >"Species annotation"</button>
        </Show>
    }
}

#[component]
pub fn SpeciesConfig() -> impl IntoView {
    let ctx = expect_context::<Ctx>();
    let provider = RwSignal::new(String::new());
    let model = RwSignal::new(String::new());
    let model_dir = RwSignal::new(String::new());
    let locked = move || ctx.run_request.get() || ctx.importing.get()
        || ctx.document.with(|doc| doc.as_ref().is_some_and(active));
    let local_selected = move || provider.get() == "local";
    let local_available = move || ctx.document.with(|doc| doc.as_ref().is_some_and(|doc| {
        doc["session"]["native_local_available"].as_bool() == Some(true)
    }));
    view! {
        <Show when=move || ctx.species_config.get() && ctx.document.with(|doc| doc.as_ref().is_some_and(imported_model))>
                <section id="species-configuration" class="species-config-panel" aria-label="Species annotation configuration">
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
                        <label>"Local model directory"
                            <input type="text" autocomplete="off" spellcheck="false"
                                prop:value=move || model_dir.get()
                                disabled=locked on:input=move |event| model_dir.set(event_target_value(&event))/>
                        </label>
                        <p class="muted">"Compute device: CUDA (GPU 0)"<br/>"Quantization: 4-bit NF4"</p>
                        <p class="muted">"Inference runs locally without an external LLM provider or API credentials."</p>
                        <Show when=move || !local_available()>
                            <p role="status">"Native local inference is unavailable with the production AAAIM revision."</p>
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
                    <button type="button" disabled=move || locked() || (local_selected() && !local_available()) on:click=move |_| {
                        let provider = provider.get_untracked();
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
                                    "provider": "local", "model_dir": directory.trim(), "replace_review": replace,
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
                                "provider": provider, "model": model.trim(), "external_confirmed": true,
                                "replace_review": replace,
                            }), "Could not start species annotation");
                        }
                    }>"Run species annotation"</button>
                </section>
        </Show>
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
                    <section class="species-status" aria-label="Species annotation status">
                        <p role="status"><b>"Species annotation"</b>" · "{label}</p>
                        {elapsed.map(|elapsed| view! { <span aria-label="Elapsed time">{elapsed}</span> })}
                        {running.then(|| view! { <progress aria-label="Species annotation in progress"></progress> })}
                        {(running && state == "running").then(|| view! {
                            <button type="button" disabled=move || ctx.run_request.get() on:click=move |_| {
                                submit(ctx, document.clone(), "/api/species/cancel",
                                    json!({"run_id": run_id}), "Could not cancel species annotation");
                            }>"Cancel species annotation"</button>
                        })}
                    </section>
                }.into_any()
            }}
        </Show>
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
