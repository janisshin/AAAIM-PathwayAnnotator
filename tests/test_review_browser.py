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

                async def serve_extended_fixture(route):
                    await route.fulfill(json=document)

                await page.route("**/api/contract", serve_extended_fixture)
                await page.goto(bridge_url)
                complex_row = row(page, "CPLX")
                await complex_row.get_by_role("button", name="Details").click()
                await playwright.expect(complex_row.locator(".cand")).to_have_count(6)
                await playwright.expect(complex_row).to_contain_text(
                    "More saved candidates beyond this preview: 1.",
                )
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
                    release.set()
                    await page.wait_for_function("window.reviewBodies.length === 2")
                    assert await page.evaluate("window.reviewBodies") == [2, 1]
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
                    await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("AAAIM annotation not run")

                    await upload(b"This is not SBML.")
                    await playwright.expect(page.locator("p.error")).to_contain_text("Could not read")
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
                await row(page, "S_IN").get_by_role("button", name="Details").click()
                await playwright.expect(row(page, "S_IN").locator(".details")).to_contain_text("PUBMED:12345")
                await page.get_by_role("button", name="Not run", exact=True).click()
                for sid, annotation in (
                    ("S_OUT", "isDescribedBy"), ("S_MOD", "bqmodel:is"), ("S_PART", "component subunit_a"),
                ):
                    await playwright.expect(row(page, sid).locator(".row")).to_contain_text("Not run")
                    await row(page, sid).get_by_role("button", name="Details").click()
                    await playwright.expect(row(page, sid).locator(".details")).to_contain_text(annotation)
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
