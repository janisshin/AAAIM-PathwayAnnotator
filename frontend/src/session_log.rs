//! In-memory application event log shared by the session and review UI.

use leptos::{html, prelude::*};
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::{spawn_local, JsFuture};

#[derive(Clone, Copy)]
pub enum Severity {
    Info,
    Success,
    Warning,
    Error,
}

impl Severity {
    fn label(self) -> &'static str {
        match self {
            Self::Info => "INFO",
            Self::Success => "SUCCESS",
            Self::Warning => "WARNING",
            Self::Error => "ERROR",
        }
    }
}

#[derive(Clone)]
struct Entry {
    timestamp: String,
    severity: Severity,
    message: String,
}

#[derive(Clone, Copy)]
pub struct SessionLog {
    entries: RwSignal<Vec<Entry>>,
}

impl SessionLog {
    pub fn new() -> Self {
        Self { entries: RwSignal::new(Vec::new()) }
    }

    /// Append an event. Callers supply a user-safe message, never a raw payload.
    pub fn write(self, severity: Severity, message: impl Into<String>) {
        let now = js_sys::Date::new_0();
        let timestamp = format!(
            "{:04}-{:02}-{:02} {:02}:{:02}:{:02}",
            now.get_full_year(), now.get_month() + 1, now.get_date(),
            now.get_hours(), now.get_minutes(), now.get_seconds(),
        );
        self.entries.update(|entries| entries.push(Entry {
            timestamp,
            severity,
            message: message.into(),
        }));
    }

    fn plain_text(self) -> String {
        self.entries.with_untracked(|entries| {
            entries.iter().map(|entry| {
                format!("{} [{}] {}", entry.timestamp, entry.severity.label(), entry.message)
            }).collect::<Vec<_>>().join("\n")
        })
    }
}

#[component]
pub fn SessionLogPanel(log: SessionLog) -> impl IntoView {
    let expanded = RwSignal::new(false);
    let following = RwSignal::new(true);
    let last_scroll_top = RwSignal::new(0);
    let copy_status = RwSignal::new("");
    let body = NodeRef::<html::Div>::new();

    Effect::new(move |_| {
        let _ = log.entries.with(Vec::len);
        if expanded.get() && following.get_untracked() {
            // Wait for the rendered list to grow before reading its scroll height.
            request_animation_frame(move || {
                if expanded.get_untracked() && following.get_untracked() {
                    if let Some(node) = body.get_untracked() {
                        node.set_scroll_top(node.scroll_height());
                        last_scroll_top.set(node.scroll_top());
                    }
                }
            });
        }
    });

    view! {
        <section class="session-log" aria-labelledby="session-log-heading">
            <div class="session-log-header">
                <h2 id="session-log-heading">"Session log"</h2>
                <button
                    type="button"
                    aria-controls="session-log-body"
                    aria-expanded=move || expanded.get().to_string()
                    on:click=move |_| expanded.update(|value| *value = !*value)
                >
                    <span aria-hidden="true">{move || if expanded.get() { "⌄" } else { "›" }}</span>
                    {move || if expanded.get() { "Hide log" } else { "Show log" }}
                </button>
                <button type="button" on:click=move |_| {
                    let contents = log.plain_text();
                    copy_status.set("");
                    spawn_local(async move {
                        let clipboard = web_sys::window().and_then(|window| {
                            js_sys::Reflect::get(window.navigator().as_ref(), &JsValue::from_str("clipboard"))
                                .ok()?.dyn_into::<web_sys::Clipboard>().ok()
                        });
                        let copied = if let Some(clipboard) = clipboard {
                            JsFuture::from(clipboard.write_text(&contents)).await.is_ok()
                        } else {
                            false
                        };
                        copy_status.set(if copied { "Log copied." } else { "Could not copy the log." });
                    });
                }>"Copy log"</button>
                <span class="session-log-feedback" role="status">{copy_status}</span>
            </div>
            <p class="session-log-summary" hidden=move || expanded.get() role="status">
                {move || log.entries.with(|entries| entries.last().map(|entry| {
                    format!("{} · {}", entry.severity.label(), entry.message)
                }))}
            </p>
            <div
                id="session-log-body"
                class="session-log-body"
                role="log"
                aria-label="Session log entries"
                tabindex="0"
                hidden=move || !expanded.get()
                node_ref=body
                on:scroll=move |_| {
                    if expanded.get_untracked() {
                        if let Some(node) = body.get_untracked() {
                            let top = node.scroll_top();
                            // A delayed scroll event for the previous position
                            // must not cancel following after the content grows.
                            if top != last_scroll_top.get_untracked() {
                                last_scroll_top.set(top);
                                following.set(node.scroll_height() - top - node.client_height() <= 2);
                            }
                        }
                    }
                }
            >
                <ol>
                    <For
                        each=move || log.entries.get().into_iter().enumerate()
                        key=|(index, _)| *index
                        children=move |(_, entry)| {
                            let severity = entry.severity.label();
                            view! {
                                <li class="session-log-entry" data-severity=severity>
                                    <time>{entry.timestamp}</time>
                                    <b>{severity}</b>
                                    <span>{entry.message}</span>
                                </li>
                            }
                        }
                    />
                </ol>
            </div>
        </section>
    }
}
