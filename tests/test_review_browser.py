"""Browser regressions for the built Phase 3 frontend and loopback bridge."""

import asyncio
import os
import re
from copy import deepcopy
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest

from companion import bridge

playwright = pytest.importorskip("playwright.async_api")
pytestmark = pytest.mark.skipif(
    not (bridge.FRONTEND_DIST / "index.html").is_file(),
    reason="Build the frontend with Trunk before running the browser tests.",
)


@pytest.fixture
def bridge_url(monkeypatch):
    monkeypatch.setattr(bridge, "SESSION", bridge.ReviewSession())
    with ThreadingHTTPServer((bridge.HOST, 0), bridge.BridgeHandler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://{bridge.HOST}:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def row(page, sid):
    return page.locator("li.item").filter(
        has=page.locator("span.id", has_text=re.compile(f"^{sid}$")),
    )


async def launch_browser(api):
    executable = os.environ.get("AAAIM_TEST_BROWSER")
    return await api.chromium.launch(executable_path=executable, headless=True)


def test_late_review_response_cannot_roll_back_the_gui(bridge_url):
    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                # Mark the browser frame after each review body has reached the app.
                await page.add_init_script("""
                    window.reviewBodies = [];
                    const readText = Response.prototype.text;
                    Response.prototype.text = async function () {
                        const body = await readText.call(this);
                        if (new URL(this.url).pathname === "/api/review") {
                            const size = JSON.parse(body).review_decisions.length;
                            requestAnimationFrame(() => window.reviewBodies.push(size));
                        }
                        return body;
                    };
                """)
                first_recorded = asyncio.Event()
                release_first = asyncio.Event()

                async def reorder(route):
                    sid = route.request.post_data_json["element"]["sid"]
                    response = await route.fetch()
                    if sid == "TP53":
                        first_recorded.set()
                        await release_first.wait()
                    await route.fulfill(response=response)

                await page.route("**/api/review", reorder)
                await page.goto(bridge_url)
                progress = page.locator(".progress").first
                await playwright.expect(progress).to_contain_text("suggested 3")
                to_review = page.get_by_role("button", name="To review", exact=True)
                no_suggestion = page.get_by_role("button", name="No suggestion", exact=True)
                await to_review.click()
                await row(page, "P53").get_by_role("button", name="Details").click()
                await row(page, "TP53").locator(".row").get_by_role("button", name="Reject").click()
                await asyncio.wait_for(first_recorded.wait(), timeout=5)
                await row(page, "P53").locator(".details").get_by_role("button", name="Reject").click()
                await playwright.expect(progress).to_contain_text("suggested 1")
                release_first.set()
                await page.wait_for_function("window.reviewBodies.length === 2")
                assert await page.evaluate("window.reviewBodies") == [2, 1]
                result = await page.request.get(f"{bridge_url}/api/contract")
                document = await result.json()
                assert [(d["element"]["sid"], d["state"]) for d in document["review_decisions"]] == [
                    ("TP53", "rejected"), ("P53", "rejected"),
                ]
                await playwright.expect(progress).to_contain_text("suggested 1")
                await playwright.expect(progress).to_contain_text("no candidate 3")
                await playwright.expect(row(page, "TP53")).to_have_count(0)
                await playwright.expect(row(page, "P53")).to_have_count(0)
                await no_suggestion.click()
                for sid in ("TP53", "P53"):
                    await playwright.expect(row(page, sid).locator(".row")).to_contain_text("No candidate")
                    await playwright.expect(row(page, sid).locator(".row .dot")).to_have_class(
                        re.compile(r"^dot\s*$"),
                    )
                await playwright.expect(row(page, "P53").locator(".details")).to_contain_text("Rejected")
                await row(page, "P53").get_by_role("button", name="Restore").click()
                await playwright.expect(row(page, "P53")).to_have_count(0)
                await to_review.click()
                await playwright.expect(row(page, "P53").locator(".details")).to_contain_text("AAAIM recommendation")
                await playwright.expect(progress).to_contain_text("suggested 2")
                await playwright.expect(progress).to_contain_text("2 of 7 identified")
                log = page.locator(".session-log-entry")
                await playwright.expect(log.filter(has_text="Recommendation rejected.")).to_have_count(2)
                await playwright.expect(log.last).to_contain_text("Recommendation restored.")
                gene = row(page, "P53")
                await gene.locator(".row").get_by_role("button", name="Accept", exact=True).click()
                await playwright.expect(log.last).to_contain_text("Recommendation accepted for review.")
                await gene.get_by_placeholder("CHEBI:15422, uniprot:P12345 or a URL").fill("UNIPROT:P04637")
                await gene.get_by_role("button", name="Add", exact=True).click()
                await playwright.expect(log.last).to_contain_text("Manual annotation addition recorded for review.")
            finally:
                await browser.close()

    asyncio.run(check())


def test_candidate_notice_accommodates_more_than_five_endorsed_components(bridge_url):
    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                document = bridge.SESSION.contract_payload()
                complex_element = next(
                    element for element in document["elements"]
                    if element["identity"]["sid"] == "CPLX"
                )
                engine = complex_element["engine_result"]
                for index in range(3, 7):
                    group = deepcopy(engine["recommendations"][0])
                    group["proposal_id"] = f"CPLX:test:{index}"
                    group["component_id"] = f"test_component_{index}"
                    for annotation in group["annotations"]:
                        annotation["component_id"] = group["component_id"]
                    engine["recommendations"].append(group)
                engine["alternatives"] = [dict(engine["recommendations"][0], proposal_id="CPLX:test:alt")]
                glucose = next(element for element in document["elements"] if element["identity"]["sid"] == "GLC")
                alternatives = glucose["engine_result"]["alternatives"]
                for index in range(2, 7):
                    alternatives.append(dict(alternatives[0], proposal_id=f"GLC:test:{index}", label=f"Alternative {index}"))
                unassigned = next(element for element in document["elements"] if element["identity"]["sid"] == "UNK")
                unassigned["engine_result"] = dict(
                    glucose["engine_result"], status="recommendation_available", ranking_provenance="retrieval",
                    recommendations=[], alternatives=[
                        dict(group, proposal_id=f"UNK:test:{index}")
                        for index, group in enumerate(alternatives[:2])
                    ],
                )

                async def serve_extended_fixture(route):
                    await route.fulfill(json=document)

                await page.route("**/api/contract", serve_extended_fixture)
                await page.goto(bridge_url)
                complex_row = row(page, "CPLX")
                await complex_row.get_by_role("button", name="Details").click()
                await playwright.expect(complex_row.locator(".cand")).to_have_count(6)
                await playwright.expect(complex_row.get_by_role("heading", name="Recommended annotations", exact=True)).to_be_visible()
                await playwright.expect(complex_row.get_by_role("heading", name="Ranked alternatives", exact=True)).to_have_count(0)
                await playwright.expect(complex_row).to_contain_text(
                    "More saved candidates beyond this preview: 1.",
                )
                await row(page, "GLC").get_by_role("button", name="Details").click()
                glucose_details = row(page, "GLC").locator(".details")
                recommended = glucose_details.get_by_role("region", name="Recommended annotation", exact=True)
                ranked = glucose_details.get_by_role("region", name="Ranked alternatives", exact=True)
                await playwright.expect(recommended.locator(".cand")).to_have_count(1)
                await playwright.expect(ranked.locator(".cand")).to_have_count(4)
                assert await ranked.locator(".rank").all_text_contents() == ["2", "3", "4", "5"]
                await playwright.expect(ranked.locator(".cand").nth(1)).to_contain_text("Alternative 2")
                await playwright.expect(ranked.locator(".cand").last).to_contain_text("Alternative 4")
                await playwright.expect(glucose_details).to_contain_text("More saved candidates beyond this preview: 2.")
                unassigned_row = row(page, "UNK")
                await unassigned_row.get_by_role("button", name="Details").click()
                retrieved = unassigned_row.get_by_role("region", name="Ranked alternatives", exact=True)
                await playwright.expect(retrieved.locator(".cand")).to_have_count(2)
                await playwright.expect(retrieved).not_to_contain_text("These candidates keep AAAIM retrieval order")
            finally:
                await browser.close()

    asyncio.run(check())


def test_open_sbml_replaces_session_and_discards_late_review_response(bridge_url):
    source = (Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml").read_bytes()

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                await page.add_init_script("""
                    window.reviewBodies = [];
                    const readText = Response.prototype.text;
                    Response.prototype.text = async function () {
                        const body = await readText.call(this);
                        if (new URL(this.url).pathname === "/api/review") {
                            const sequence = JSON.parse(body).session.snapshot;
                            requestAnimationFrame(() => window.reviewBodies.push(sequence));
                        }
                        return body;
                    };
                """)
                recorded = asyncio.Event()
                release = asyncio.Event()

                async def hold_first_review(route):
                    response = await route.fetch()
                    if route.request.post_data_json["element"]["sid"] == "TP53":
                        recorded.set()
                        await release.wait()
                    await route.fulfill(response=response)

                async def upload(contents):
                    await page.get_by_label("Open model").set_input_files({
                        "name": "model.xml", "mimeType": "application/xml", "buffer": contents,
                    })

                try:
                    await page.route("**/api/review", hold_first_review)
                    await page.goto(bridge_url)
                    rejected_origin = await page.request.post(
                        f"{bridge_url}/api/model", data=source,
                        headers={"Origin": "https://example.invalid", "Content-Type": "application/octet-stream"},
                    )
                    assert rejected_origin.status == 403
                    await row(page, "TP53").locator(".row").get_by_role("button", name="Reject").click()
                    await asyncio.wait_for(recorded.wait(), timeout=5)
                    await row(page, "P53").locator(".row").get_by_role("button", name="Reject").click()
                    await page.wait_for_function("window.reviewBodies[0] === 2")
                    dialogs = []

                    async def decline(dialog):
                        dialogs.append(dialog.message)
                        await dialog.dismiss()

                    page.once("dialog", decline)
                    await upload(source)
                    assert dialogs == ["Open this model and discard unsaved review decisions?"]
                    await playwright.expect(page.locator(".file")).to_contain_text("synthetic_phase2")
                    page.once("dialog", lambda dialog: dialog.accept())
                    await upload(source)
                    await playwright.expect(page.locator(".file")).to_contain_text("Synthetic import model")
                    log = page.locator(".session-log-entry")
                    await playwright.expect(log.last).to_contain_text("Local SBML model imported.")
                    logged_before_stale = await log.all_text_contents()
                    release.set()
                    await page.wait_for_function("window.reviewBodies.length === 2")
                    assert await page.evaluate("window.reviewBodies") == [2, 1]
                    assert await log.all_text_contents() == logged_before_stale
                    await playwright.expect(page.locator(".file")).to_contain_text("Synthetic import model")
                    await playwright.expect(page.locator(".progress").first).to_contain_text("1 of 3 identified")
                    await playwright.expect(page.locator(".progress").first).to_contain_text("Not run 2")
                    await playwright.expect(page.locator(".progress").nth(1)).to_contain_text("Not run 1")
                    await playwright.expect(row(page, "TP53")).to_have_count(0)
                    await row(page, "S_IN").get_by_role("button", name="Details").click()
                    await playwright.expect(row(page, "S_IN").locator(".details").get_by_role("link")).to_have_attribute(
                        "href", "https://identifiers.org/CHEBI:17234",
                    )
                    await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("Compartment vessel")
                    await playwright.expect(row(page, "S_IN").get_by_role("button", name="Remove")).to_have_count(0)
                    await page.get_by_role("button", name="No suggestion", exact=True).click()
                    await playwright.expect(page.locator("li.item")).to_have_count(0)
                    await page.get_by_role("button", name="Not run", exact=True).click()
                    await playwright.expect(page.locator("li.item")).to_have_count(2)
                    await page.get_by_role("tab", name="Reactions").click()
                    reaction = row(page, "R_IMPORT")
                    await playwright.expect(reaction.locator(".arrow")).to_contain_text("⇌")
                    await reaction.get_by_role("button", name="2.5 Synthetic substrate").click()
                    await reaction.get_by_role("button", name="Show in Molecules list").click()
                    await playwright.expect(row(page, "S_IN").locator(".row .source")).to_have_text("Existing model")
                    await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("Existing model annotations")
                    await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("Annotation has not been run.")

                    await upload(b"This is not SBML.")
                    await playwright.expect(log.last).to_contain_text("Model import failed. Could not read")
                    await playwright.expect(page.locator(".file")).to_contain_text("Synthetic import model")
                    await upload(source.replace(b"Synthetic substrate", b"Second substrate"))
                    await playwright.expect(row(page, "S_IN")).to_contain_text("Second substrate")
                    result = await page.request.get(f"{bridge_url}/api/contract")
                    current = await result.json()
                    assert current["session"]["snapshot"] == 4
                    assert current["review_decisions"] == []
                    assert current["session"]["mode"] == "imported"
                finally:
                    release.set()
            finally:
                await browser.close()

    asyncio.run(check())


def test_identity_progress_uses_qualifier_family_and_scope(bridge_url):
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"
    session = bridge.SESSION
    initial = session.contract_payload()["session"]
    document = session.open_model(
        fixture.read_bytes(), session_id=initial["id"], snapshot=str(initial["snapshot"]),
    )
    elements = {element["identity"]["sid"]: element for element in document["elements"]}
    citation = {
        "term": "PUBMED:12345", "resource_uri": "https://identifiers.org/pubmed:12345",
        "qualifier": "isDescribedBy", "qualifier_kind": "biological", "scope": "whole_entity",
    }
    model = {
        "term": "MODEL:fixture", "qualifier": "is", "qualifier_kind": "model",
        "scope": "whole_entity",
    }
    component = {
        "term": "UNIPROT:P04637", "qualifier": "is", "qualifier_kind": "biological",
        "scope": "component", "component_id": "subunit_a",
    }
    elements["S_IN"]["existing_annotations"].insert(0, citation)
    elements["S_OUT"]["existing_annotations"] = [citation]
    elements["S_MOD"]["existing_annotations"] = [model]
    subunit_only = deepcopy(elements["S_MOD"])
    subunit_only["identity"]["sid"] = "S_PART"
    subunit_only["display_name"] = "Component-only evidence"
    subunit_only["existing_annotations"] = [component]
    document["elements"].append(subunit_only)

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()

                async def serve_synthetic_assertions(route):
                    await route.fulfill(json=document)

                await page.route("**/api/contract", serve_synthetic_assertions)
                await page.goto(bridge_url)
                await playwright.expect(page.locator(".progress").first).to_contain_text("1 of 4 identified")
                await playwright.expect(row(page, "S_IN").locator(".row")).to_contain_text("Identified as CHEBI:17234")
                await playwright.expect(row(page, "S_IN").locator(".row .source")).to_have_text("Existing model")
                await row(page, "S_IN").get_by_role("button", name="Details").click()
                await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("PUBMED:12345")
                await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("Existing model annotations")
                await page.get_by_role("button", name="Not run", exact=True).click()
                for sid, annotation in (
                    ("S_OUT", "isDescribedBy"), ("S_MOD", "bqmodel:is"), ("S_PART", "component subunit_a"),
                ):
                    await playwright.expect(row(page, sid).locator(".row")).to_contain_text("Not run")
                    await playwright.expect(row(page, sid).locator(".row .source")).to_have_text("—")
                    await row(page, sid).get_by_role("button", name="Details").click()
                    details = row(page, sid).locator(".details")
                    await playwright.expect(details.get_by_role("heading", name="Existing model annotations")).to_be_visible()
                    await playwright.expect(details).to_contain_text("originated from the imported SBML")
                    await playwright.expect(details).to_contain_text(annotation)
                    await playwright.expect(details).to_contain_text("Annotation has not been run.")
                await page.get_by_role("button", name="Identified", exact=True).click()
                await playwright.expect(page.locator("li.item")).to_have_count(1)
                await playwright.expect(row(page, "S_IN")).to_be_visible()
                await page.get_by_role("tab", name="Reactions").click()
                await page.get_by_role("button", name="All", exact=True).click()
                reaction = row(page, "R_IMPORT")
                await reaction.get_by_role("button", name="2.5 Synthetic substrate").click()
                card = reaction.locator(".chip-card-body").filter(has_text="Identified as CHEBI:17234")
                await playwright.expect(card.get_by_role("link", name="Check in database")).to_have_attribute(
                    "href", "https://identifiers.org/CHEBI:17234",
                )
            finally:
                await browser.close()

    asyncio.run(check())


def test_session_log_retains_history_copies_text_and_follows_only_at_bottom(bridge_url):
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"
    source = fixture.read_bytes()
    sentinel = "PRIVATE_MODEL_CONTENT_SENTINEL"
    invalid = source.replace(b'species="S_IN"', f'species="{sentinel}"'.encode())

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                context = await browser.new_context(permissions=["clipboard-read", "clipboard-write"])
                page = await context.new_page()
                await page.goto(bridge_url)
                panel = page.locator("header.top + main > section.session-log:first-child")
                entries = panel.locator(".session-log-entry")
                body = panel.locator(".session-log-body")
                hide = panel.get_by_role("button", name="Hide log")
                show = panel.get_by_role("button", name="Show log")
                await playwright.expect(show).to_have_attribute("aria-expanded", "false")
                await playwright.expect(body).to_be_hidden()
                await playwright.expect(entries).to_have_count(2)
                assert await panel.evaluate(
                    "node => Boolean(node.compareDocumentPosition(document.querySelector('.overview')) & Node.DOCUMENT_POSITION_FOLLOWING)"
                )
                await playwright.expect(entries.first).to_contain_text("Application initialized.")
                await playwright.expect(entries.last).to_contain_text("Saved-output review session loaded.")

                async def upload(contents, target=page):
                    await target.get_by_label("Open model").set_input_files({
                        "name": "model.xml", "mimeType": "application/xml", "buffer": contents,
                    })

                await upload(invalid)
                await playwright.expect(entries.last).to_contain_text("Model import failed. Invalid or unsupported SBML")
                await playwright.expect(entries.last).to_have_attribute("data-severity", "ERROR")
                await playwright.expect(panel).not_to_contain_text(sentinel)
                await upload(source)
                await playwright.expect(panel.locator(".session-log-summary")).to_have_text(
                    "SUCCESS · Local SBML model imported.",
                )
                await playwright.expect(body).not_to_be_visible()

                await panel.get_by_role("button", name="Copy log").click()
                await playwright.expect(panel.get_by_role("status").filter(has_text="Log copied.")).to_be_visible()
                copied = await page.evaluate("navigator.clipboard.readText()")
                lines = copied.splitlines()
                assert len(lines) == 5
                assert all(re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \[(INFO|SUCCESS|ERROR)\] ", line) for line in lines)
                assert [line.split("] ", 1)[1] for line in lines[:2]] == [
                    "Application initialized.", "Saved-output review session loaded.",
                ]
                assert "Model import failed." in lines[2]
                assert lines[3].endswith("[INFO] Previous model session replaced.")
                assert lines[4].endswith("[SUCCESS] Local SBML model imported.")
                assert sentinel not in copied

                await show.click()
                await playwright.expect(hide).to_have_attribute("aria-expanded", "true")
                await playwright.expect(body).to_be_visible()
                await playwright.expect(entries).to_have_count(5)
                history = await entries.all_text_contents()
                await page.evaluate("navigator.clipboard.writeText('clipboard replaced')")
                await panel.get_by_role("button", name="Copy log").click()
                await playwright.expect(panel.get_by_role("status").filter(has_text="Log copied.")).to_be_visible()
                assert await page.evaluate("navigator.clipboard.readText()") == copied
                await hide.click()
                await playwright.expect(show).to_have_attribute("aria-expanded", "false")
                await playwright.expect(body).to_be_hidden()
                await show.click()
                await playwright.expect(body).to_be_visible()
                assert await entries.all_text_contents() == history
                # A shorter viewport makes the scroll behavior test independent of font sizing.
                await body.evaluate("""node => {
                    node.style.maxHeight = '40px';
                    node.scrollTop = node.scrollHeight;
                    node.dispatchEvent(new Event('scroll'));
                    node.scrollTop = 0;
                    node.dispatchEvent(new Event('scroll'));
                }""")
                await upload(invalid)
                await playwright.expect(entries).to_have_count(6)
                assert await body.evaluate("node => node.scrollTop") == 0
                await body.evaluate("""node => {
                    node.scrollTop = node.scrollHeight;
                    node.dispatchEvent(new Event('scroll'));
                }""")
                await upload(invalid)
                await playwright.expect(entries).to_have_count(7)
                await page.wait_for_function("""() => {
                    const node = document.querySelector('.session-log-body');
                    return node.scrollHeight - node.clientHeight - node.scrollTop <= 2;
                }""", timeout=5000)
                await playwright.expect(page.locator(".progress").first).to_contain_text("1 of 3 identified")

                other_page = await context.new_page()
                await other_page.goto(bridge_url)
                await playwright.expect(other_page.locator(".session-log-entry").last).to_contain_text("Current imported model session loaded.")
                await upload(source, other_page)
                await playwright.expect(other_page.locator(".session-log-entry").last).to_contain_text("Local SBML model imported.")
                await upload(source)
                await playwright.expect(entries.last).to_have_attribute("data-severity", "WARNING")
                await playwright.expect(entries.last).to_contain_text("The model session is no longer active")
            finally:
                await browser.close()

    asyncio.run(check())


def test_live_species_status_settings_cancellation_retry_and_review(bridge_url, monkeypatch, species_workers):
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"
    monkeypatch.setattr(bridge.species_run, "rag_prerequisite", lambda checkout: None)

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                await page.goto(bridge_url)
                upload = page.get_by_label("Open model")
                await upload.set_input_files(fixture)
                status = page.get_by_role("region", name="Species annotation status")
                await playwright.expect(status).to_contain_text("Not run")
                run = status.get_by_role("button", name="Annotate!")
                await playwright.expect(run).to_be_visible()
                await playwright.expect(run).to_be_disabled()
                await playwright.expect(status).to_contain_text("Choose an LLM provider")
                assert not species_workers
                toolbar = page.locator("header.top")
                await playwright.expect(toolbar.get_by_role("button", name="Settings")).to_have_count(0)
                await playwright.expect(toolbar.get_by_role("button", name="Species annotation", exact=True)).to_have_count(0)
                settings = status.get_by_role("button", name="Settings")
                panel = status.get_by_role("region", name="Species annotation configuration")
                await playwright.expect(panel).to_have_count(0)
                await settings.click()
                await playwright.expect(settings).to_have_attribute("aria-expanded", "true")
                await playwright.expect(panel).to_be_visible()
                direct = panel.get_by_role("radio", name="Direct")
                rag = panel.get_by_role("radio", name="RAG")
                await playwright.expect(direct).to_be_checked()
                await rag.check()
                await playwright.expect(direct).not_to_be_checked()
                await playwright.expect(rag).to_be_checked()
                await direct.check()
                await playwright.expect(rag).not_to_be_checked()
                await settings.click()
                await playwright.expect(panel).to_have_count(0)
                await settings.click()
                await playwright.expect(direct).to_be_checked()
                await page.get_by_label("LLM provider").select_option("openai")
                await playwright.expect(run).to_be_disabled()
                await playwright.expect(status).to_contain_text("Enter the provider")
                await playwright.expect(page.locator(".species-config-panel")).to_contain_text("OPENAI_API_KEY is available")
                await page.get_by_role("textbox", name="Model", exact=True).fill("gpt-test-wait")
                await playwright.expect(run).to_be_enabled()
                log = page.locator(".session-log-entry")
                dialogs = []

                async def decline(dialog):
                    dialogs.append(dialog.message)
                    await dialog.dismiss()

                page.once("dialog", decline)
                await run.click()
                assert "model-derived information to OpenAI" in dialogs[-1]
                assert not species_workers
                log_toggle = page.get_by_role("button", name="Show log")
                await playwright.expect(log_toggle).to_have_attribute("aria-expanded", "false")
                page.once("dialog", lambda dialog: dialog.accept())
                await run.click()
                await playwright.expect(status).to_contain_text("Running")
                await playwright.expect(log_toggle).to_have_attribute("aria-expanded", "false")
                await playwright.expect(status.get_by_label("Elapsed time")).to_be_visible()
                await playwright.expect(status.get_by_role("progressbar")).to_be_visible()
                await playwright.expect(direct).to_be_disabled()
                await playwright.expect(rag).to_be_disabled()
                stages = status.get_by_role("list", name="Annotation stages")
                await playwright.expect(stages.locator("[aria-current=step]")).to_have_text(
                    "AAAIM species workflow (Direct) · In progress"
                )
                await playwright.expect(stages).to_contain_text("Initializing annotation worker · Completed")
                await playwright.expect(stages).to_contain_text("Preparing annotation results · Pending")
                await playwright.expect(status.get_by_role("progressbar")).not_to_have_attribute("value", re.compile(".+"))
                await playwright.expect(upload).to_be_disabled()
                await playwright.expect(run).to_be_disabled()
                await page.get_by_role("tab", name="Reactions").click()
                await playwright.expect(row(page, "R_IMPORT")).to_contain_text("Not run")
                await status.get_by_role("button", name="Cancel species annotation").click()
                await playwright.expect(status).to_contain_text("Cancelled")
                await playwright.expect(stages).to_contain_text("AAAIM species workflow (Direct) · Stopped")
                await playwright.expect(stages).to_contain_text("Preparing annotation results · Not reached")
                await playwright.expect(rag).to_be_enabled()
                await playwright.expect(page.get_by_role("button", name="Show log")).to_be_visible()
                await playwright.expect(page.locator(".session-log-summary")).to_contain_text("Species annotation cancelled")
                old = await (await page.request.get(f"{bridge_url}/api/contract")).json()

                stale_delivered = asyncio.Event()

                async def stale_poll(route):
                    if route.request.method == "GET" and not stale_delivered.is_set():
                        await route.fulfill(json=old)
                        stale_delivered.set()
                    else:
                        await route.continue_()

                await page.route("**/api/species", stale_poll)
                page.once("dialog", lambda dialog: dialog.accept())
                await run.click()
                await playwright.expect(status).to_contain_text("Running")
                await asyncio.wait_for(stale_delivered.wait(), timeout=5)
                (species_workers[-1].directory / "release").touch()
                await playwright.expect(status).to_contain_text("Completed")
                await playwright.expect(stages).to_contain_text("Preparing annotation results · Completed")
                await playwright.expect(page.get_by_role("button", name="Show log")).to_be_visible()
                await page.get_by_role("tab", name="Molecules").click()
                await playwright.expect(page.locator(".molecules-head")).to_contain_text("Annotation source")
                await playwright.expect(row(page, "S_IN").locator(".row .source")).to_have_text("Existing model + AAAIM")
                await playwright.expect(row(page, "S_OUT").locator(".row .source")).to_have_text("AAAIM")
                await row(page, "S_OUT").get_by_role("button", name="Details").click()
                details = row(page, "S_OUT").locator(".details")
                await playwright.expect(details.get_by_role("heading", name="Existing model annotations")).to_have_count(0)
                await playwright.expect(details.get_by_role("heading", name="AAAIM annotation results", exact=True)).to_be_visible()
                await playwright.expect(details.get_by_role("heading", name="Recommended annotation", exact=True)).to_be_visible()
                await playwright.expect(details.get_by_role("heading", name="Ranked alternatives", exact=True)).to_have_count(0)
                await playwright.expect(details).to_contain_text("Synthetic gene component")
                await details.get_by_role("button", name="Accept", exact=True).click()
                await playwright.expect(details).to_contain_text("Accepted as a review decision")
                await playwright.expect(row(page, "S_MOD")).to_contain_text("Abstained")
                await playwright.expect(page.locator(".progress").first).to_contain_text("1 of 3 identified")
                await page.get_by_role("button", name="Show log").click()
                await playwright.expect(log.filter(has_text="Species annotation cancelled.")).to_have_count(1)
                await playwright.expect(log.filter(has_text="Species annotation completed.")).to_have_count(1)
                await playwright.expect(log.filter(has_text="Retrieval method: Direct")).to_have_count(2)
                await playwright.expect(log.last).to_contain_text("Recommendation accepted for review.")

                page.once("dialog", decline)
                await run.click()
                assert "discards their review decisions" in dialogs[-1]
                await playwright.expect(details).to_contain_text("Accepted as a review decision")
                assert len(species_workers) == 2
                await page.get_by_role("button", name="Hide log").click()
                await page.get_by_role("textbox", name="Model", exact=True).fill("gpt-test-fail")
                page.once("dialog", lambda dialog: dialog.accept())
                await run.click()
                await playwright.expect(status).to_contain_text("Failed")
                await playwright.expect(log_toggle).to_have_attribute("aria-expanded", "false")
                await playwright.expect(page.locator(".session-log-summary")).to_contain_text("ERROR")
                await playwright.expect(details).to_contain_text("Accepted as a review decision")

                await rag.check()
                await page.get_by_role("textbox", name="Model", exact=True).fill("gpt-test-rag")
                page.once("dialog", lambda dialog: dialog.accept())
                async with page.expect_request(lambda req: req.url.endswith("/api/species") and req.method == "POST") as request:
                    await run.click()
                assert (await request.value).post_data_json["method"] == "rag"
                await playwright.expect(stages).to_contain_text("AAAIM species workflow (RAG) · Completed")
                await playwright.expect(details).not_to_contain_text("Accepted as a review decision")
            finally:
                bridge.SESSION.shutdown_species()
                await browser.close()

    asyncio.run(check())


def test_annotation_source_column_and_details_provenance(bridge_url):
    source = (Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml").read_bytes()

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                await page.goto(bridge_url)
                await playwright.expect(page.locator(".molecules-head")).to_contain_text("Annotation source")
                await playwright.expect(page.locator(".molecules-head .source")).to_have_attribute(
                    "title",
                    "Existing model means a whole-entity biological identity already present in the imported model. AAAIM means proposals currently available for review. It does not mean an annotation has been applied to the model.",
                )
                await playwright.expect(row(page, "GLC").locator(".row .source")).to_have_text("Existing model + AAAIM")
                await playwright.expect(row(page, "LAC").locator(".row .source")).to_have_text("Existing model")
                await playwright.expect(row(page, "TP53").locator(".row .source")).to_have_text("AAAIM")
                await playwright.expect(row(page, "UNK").locator(".row .source")).to_have_text("—")
                await row(page, "LAC").get_by_role("button", name="Details").click()
                lactate = row(page, "LAC").locator(".details")
                await playwright.expect(lactate).to_contain_text("Existing model annotations")
                await playwright.expect(lactate).to_contain_text("CHEBI:24996")
                await playwright.expect(lactate).to_contain_text(
                    "No new candidates found. Existing model annotation retained."
                )
                await playwright.expect(lactate).not_to_contain_text("Annotation failed technically")
                await playwright.expect(page.locator(".progress").first).to_contain_text("2 of 7 identified")
                await row(page, "TP53").locator(".row").get_by_role("button", name="Reject").click()
                await playwright.expect(row(page, "TP53").locator(".row .source")).to_have_text("—")
                await page.get_by_role("button", name="No suggestion", exact=True).click()
                await row(page, "TP53").get_by_role("button", name="Details").click()
                await row(page, "TP53").get_by_role("button", name="Restore").click()
                await page.get_by_role("button", name="All", exact=True).click()
                await playwright.expect(row(page, "TP53").locator(".row .source")).to_have_text("AAAIM")
                gene_details = row(page, "TP53").locator(".details")
                await playwright.expect(gene_details.get_by_role("heading", name="Existing model annotations")).to_have_count(0)
                await playwright.expect(gene_details).not_to_contain_text("were already recorded")
                await playwright.expect(gene_details.locator(".terms.edit")).to_have_count(0)
                await playwright.expect(gene_details.get_by_role("button", name="Add", exact=True)).to_be_visible()
                await playwright.expect(gene_details.get_by_role("heading", name="AAAIM annotation results", exact=True)).to_be_visible()
                page.once("dialog", lambda dialog: dialog.accept())
                await page.get_by_label("Open model").set_input_files({
                    "name": "model.xml", "mimeType": "application/xml", "buffer": source,
                })
                await playwright.expect(page.locator(".file")).to_contain_text("Synthetic import model")
                await playwright.expect(row(page, "S_IN").locator(".row .source")).to_have_text("Existing model")
                await playwright.expect(row(page, "S_OUT").locator(".row .source")).to_have_text("—")
                await row(page, "S_OUT").get_by_role("button", name="Details").click()
                details = row(page, "S_OUT").locator(".details")
                await playwright.expect(details.get_by_role("heading", name="Existing model annotations")).to_have_count(0)
                await playwright.expect(details).not_to_contain_text("originated from the imported SBML")
                await playwright.expect(details.locator(".terms")).to_have_count(0)
                await playwright.expect(details.get_by_role("heading", name="AAAIM annotation results", exact=True)).to_be_visible()
                await playwright.expect(details.locator(".cand")).to_have_count(0)
                await playwright.expect(details.get_by_role("heading", level=5)).to_have_count(0)
                await playwright.expect(details).to_contain_text("Annotation has not been run.")
                await row(page, "S_IN").get_by_role("button", name="Details").click()
                details = row(page, "S_IN").locator(".details")
                await playwright.expect(details.get_by_role("heading", name="Existing model annotations")).to_be_visible()
                await playwright.expect(details).to_contain_text("originated from the imported SBML")
                await playwright.expect(details).to_contain_text("CHEBI:17234")
                await playwright.expect(details).to_contain_text("Annotation has not been run.")
            finally:
                await browser.close()

    asyncio.run(check())


def test_annotation_results_groups_follow_engine_provenance(bridge_url):
    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                await page.goto(bridge_url)

                async def details_for(sid):
                    element = row(page, sid)
                    await element.get_by_role("button", name="Details", exact=True).click()
                    details = element.locator(".details")
                    await playwright.expect(details.get_by_role("heading", level=4, name="AAAIM annotation results", exact=True)).to_have_count(1)
                    await playwright.expect(details.get_by_role("heading", name=re.compile(r"^(Suggestions|AAAIM recommendations)$"))).to_have_count(0)
                    return details

                glucose = await details_for("GLC")
                recommended = glucose.get_by_role("region", name="Recommended annotation", exact=True)
                ranked = glucose.get_by_role("region", name="Ranked alternatives", exact=True)
                await playwright.expect(recommended.locator(".cand")).to_have_count(1)
                await playwright.expect(recommended).to_contain_text("CHEBI:17234")
                await playwright.expect(ranked.locator(".cand")).to_have_count(1)
                await playwright.expect(ranked).to_contain_text("CHEBI:17925")
                await ranked.get_by_role("button", name="Accept", exact=True).click()
                await playwright.expect(ranked).to_contain_text("Accepted as a review decision")
                await playwright.expect(ranked.locator(".badge.high")).to_have_count(0)
                await playwright.expect(recommended.locator(".cand")).to_have_count(1)

                await recommended.get_by_role("button", name="Reject", exact=True).click()
                await playwright.expect(recommended).to_have_count(0)
                await playwright.expect(ranked.locator(".cand")).to_have_count(1)
                await playwright.expect(glucose.locator(".rejected")).to_contain_text("CHEBI:17234")
                await glucose.get_by_role("button", name="Restore", exact=True).click()
                await playwright.expect(recommended.locator(".badge.high")).to_have_text("AAAIM recommendation")
                await playwright.expect(ranked).to_contain_text("Accepted as a review decision")

                for sid, message in (
                    ("UNK", "No new candidates found."),
                    ("LAC", "No new candidates found. Existing model annotation retained."),
                ):
                    details = await details_for(sid)
                    await playwright.expect(details).to_contain_text(message)
                    await playwright.expect(details.get_by_role("heading", level=5)).to_have_count(0)
                    await playwright.expect(details.locator(".cand")).to_have_count(0)

                await page.get_by_role("tab", name="Reactions").click()
                selected = await details_for("R_HEX")
                await playwright.expect(selected.get_by_role("region", name="Recommended annotation", exact=True)).to_contain_text("KEGG:R00299")
                await playwright.expect(selected.get_by_role("region", name="Ranked alternatives", exact=True)).to_contain_text("KEGG:R01600")
                abstained = await details_for("R_UNK")
                abstained_alternatives = abstained.get_by_role("region", name="Ranked alternatives", exact=True)
                await playwright.expect(abstained).to_contain_text("AAAIM abstained from recommending an annotation.")
                await playwright.expect(abstained.get_by_role("heading", name=re.compile(r"^Recommended annotations?$"))).to_have_count(0)
                await playwright.expect(abstained_alternatives).to_contain_text("These candidates were retrieved but not endorsed by AAAIM.")
                await playwright.expect(abstained_alternatives.locator(".cand")).to_have_count(2)
                await playwright.expect(abstained_alternatives.locator(".badge.high")).to_have_count(0)
                for sid, message in (
                    ("R_FAIL", "Annotation failed technically."),
                    ("R_EX", "This element was structurally excluded."),
                ):
                    details = await details_for(sid)
                    await playwright.expect(details).to_contain_text(message)
                    await playwright.expect(details.get_by_role("heading", level=5)).to_have_count(0)
            finally:
                await browser.close()

    asyncio.run(check())


def test_local_provider_controls_and_directory_picker(bridge_url, monkeypatch, local_model_directory, tmp_path):
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"
    directory = str(local_model_directory())
    selections = iter((None, directory))
    initial_paths = []

    def choose(initial):
        initial_paths.append(initial)
        return next(selections)

    monkeypatch.setattr(bridge, "choose_model_directory", choose)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setenv("AAAIM_CHECKOUT", str(tmp_path))

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                await page.goto(bridge_url)
                await page.get_by_label("Open model").set_input_files(fixture)
                await page.get_by_role("button", name="Settings").click()
                provider = page.get_by_label("LLM provider")
                await provider.select_option("local")
                panel = page.get_by_role("region", name="Species annotation configuration")
                status = page.get_by_role("region", name="Species annotation status")
                run = status.get_by_role("button", name="Annotate!")
                rag = panel.get_by_role("radio", name="RAG")
                await rag.check()
                await playwright.expect(status).to_contain_text("requires Direct with Local model")
                await playwright.expect(run).to_be_disabled()
                await provider.select_option("openrouter")
                await playwright.expect(rag).to_be_checked()
                await playwright.expect(status).to_contain_text("existing Chroma store")
                await playwright.expect(run).to_be_disabled()
                await provider.select_option("local")
                await panel.get_by_role("radio", name="Direct").check()
                path = panel.get_by_label("Local model directory")
                browse = panel.get_by_role("button", name="Browse")
                await playwright.expect(path).to_be_editable()
                assert (await path.input_value()).endswith(
                    r"models--Qwen--Qwen3-4B-Instruct-2507\snapshots\cdbee75f17c01a7cc42f958dc650907174af0554"
                )
                await playwright.expect(run).to_be_enabled()
                await playwright.expect(panel.get_by_role("button", name="Annotate!")).to_have_count(0)
                await path.fill("")
                await playwright.expect(run).to_be_disabled()
                await playwright.expect(status).to_contain_text("Choose or enter the local model directory")
                manual_path = r"C:\Models\Manual path"
                await path.fill(manual_path)
                async with page.expect_response("**/api/model-directory"):
                    await browse.click()
                await playwright.expect(browse).to_be_enabled()
                await playwright.expect(path).to_have_value(manual_path)
                await browse.click()
                await playwright.expect(path).to_have_value(directory)
                assert initial_paths == [manual_path, manual_path]
                await playwright.expect(panel.get_by_role("textbox")).to_have_count(1)
                await playwright.expect(panel.get_by_role("combobox")).to_have_count(1)
                await playwright.expect(panel).to_contain_text("Compute device: CUDA (GPU 0)")
                await playwright.expect(panel).to_contain_text("Quantization: 4-bit NF4")
                await playwright.expect(panel).to_contain_text("The generative LLM runs on this computer.")
                await playwright.expect(panel.get_by_role("status")).to_have_count(0)
                await playwright.expect(run).to_be_enabled()
                assert (await run.bounding_box())["x"] > (await status.get_by_role("status").bounding_box())["x"]
                await provider.select_option("openrouter")
                await panel.get_by_role("textbox", name="Model", exact=True).fill("openrouter/test")
                await playwright.expect(panel.get_by_label("Local model directory")).to_have_count(0)
                await playwright.expect(status).to_contain_text("Set OPENROUTER_API_KEY")
                await playwright.expect(run).to_be_disabled()
            finally:
                await browser.close()

    asyncio.run(check())


def test_mocked_local_provider_skips_external_consent_and_preserves_review_replacement_prompt(
    bridge_url, local_species_workers, local_model_directory,
):
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"
    directory = local_model_directory()

    async def check():
        async with playwright.async_playwright() as api:
            browser = await launch_browser(api)
            try:
                page = await browser.new_page()
                dialogs = []

                async def decline(dialog):
                    dialogs.append(dialog.message)
                    await dialog.dismiss()

                page.on("dialog", decline)
                await page.goto(bridge_url)
                await page.get_by_label("Open model").set_input_files(fixture)
                await page.get_by_role("button", name="Settings").click()
                await page.get_by_label("LLM provider").select_option("local")
                await page.get_by_label("Local model directory").fill(str(directory))
                run = page.get_by_role("button", name="Annotate!")
                async with page.expect_request(lambda req: req.url.endswith("/api/species") and req.method == "POST") as request:
                    await run.click()
                assert (await request.value).post_data_json == {
                    "provider": "local", "model_dir": str(directory), "method": "direct", "replace_review": False,
                }
                status = page.get_by_role("region", name="Species annotation status")
                await playwright.expect(status).to_contain_text("Completed")
                assert dialogs == []
                await row(page, "S_OUT").get_by_role("button", name="Details").click()
                details = row(page, "S_OUT").locator(".details")
                await details.get_by_role("button", name="Accept", exact=True).click()
                await playwright.expect(details).to_contain_text("Accepted as a review decision")
                await run.click()
                assert dialogs == ["A successful run replaces the previous species results and discards their review decisions."]
                assert len(local_species_workers) == 1
                await playwright.expect(details).to_contain_text("Accepted as a review decision")
                await playwright.expect(page.locator(".session-log")).not_to_contain_text(directory.name)
            finally:
                bridge.SESSION.shutdown_species()
                await browser.close()

    asyncio.run(check())
