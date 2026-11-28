import time
import httpx
import pymupdf
from playwright.sync_api import sync_playwright, expect

for url in ["http://127.0.0.1:8000/health","http://127.0.0.1:8501/_stcore/health"]:
    for _ in range(60):
        try:
            if httpx.get(url).status_code==200: break
        except httpx.HTTPError: pass
        time.sleep(1)
    else: raise RuntimeError("Service unavailable")
import os
if os.getenv("MEDLUNA_JWT_SECRET"):
    response=httpx.post("http://127.0.0.1:8000/v1/auth/register",data={"username":"browseruser","password":"SyntheticPassword123!"})
    response.raise_for_status()
with pymupdf.open() as doc:
    page=doc.new_page()
    page.insert_text((72,72),"Laboratory Report\nHemoglobin: 12 g/dL")
    raw=doc.tobytes()
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":1440,"height":900})
    page.goto("http://127.0.0.1:8501")
    if os.getenv("MEDLUNA_JWT_SECRET"):
        page.get_by_text("Privacy & access",exact=True).first.click()
        page.get_by_label("Username").fill("browseruser")
        page.get_by_label("Password",exact=True).fill("SyntheticPassword123!")
        page.get_by_role("button",name="Sign in").click()
        expect(page.get_by_text("Signed in",exact=True)).to_be_visible()
    page.get_by_text("Analyze document",exact=True).first.click()
    page.locator('input[type=file]').set_input_files({"name":"synthetic.pdf","mimeType":"application/pdf","buffer":raw})
    expect(page.get_by_text("Ready to analyze: synthetic.pdf",exact=True)).to_be_visible(timeout=30000)
    page.get_by_text("I confirm this is synthetic or approved de-identified data.",exact=True).click()
    page.get_by_role("button",name="Analyze document",exact=True).click()
    expect(page.get_by_text("Human review required. Extracted values may be incorrect.")).to_be_visible(timeout=120000)
    page.get_by_role("tab",name="Source & tables").click()
    expect(page.get_by_text("Original PDF page",exact=True)).to_be_visible()
    page.get_by_text("Page 1: Hemoglobin: 12 g/dL",exact=True).click()
    expect(page.get_by_text("Unique literal evidence match highlighted.")).to_be_visible()
    expect(page.get_by_label("Redacted source text")).to_have_value(__import__("re").compile("Hemoglobin"))
    with page.expect_download() as download:
        page.get_by_role("button",name="Export unverified JSON").click()
    import json
    with open(download.value.path(),encoding="utf-8") as exported:
        payload=json.load(exported)
    assert payload["result"]["fields"]["lab_observations"]
    with pymupdf.open() as doc:
        doc.new_page().insert_text((72,72),"Laboratory Report\nHemoglobin: 13 g/dL")
        second=doc.tobytes()
    page.locator('input[type=file]').set_input_files({"name":"second.pdf","mimeType":"application/pdf","buffer":second})
    expect(page.get_by_text("Ready to analyze: second.pdf",exact=True)).to_be_visible(timeout=30000)
    page.get_by_role("button",name="Analyze document",exact=True).click()
    page.get_by_role("tab",name="Source & tables").click()
    expect(page.get_by_label("Redacted source text")).to_have_value(__import__("re").compile("Hemoglobin: 13"),timeout=120000)
    with page.expect_download() as second_download:
        page.get_by_role("button",name="Export unverified JSON").click()
    with open(second_download.value.path(),encoding="utf-8") as exported:
        second_payload=json.load(exported)
    assert second_payload["id"] != payload["id"]
    assert any(str(row["value"]) in {"13","13.0"} for row in second_payload["result"]["fields"]["lab_observations"])
    page.get_by_role("tab",name="Compare").click()
    expect(page.get_by_text("reported_value_changed",exact=False).first).to_be_visible(timeout=120000)
    page.get_by_text("Document history",exact=True).first.click()
    page.get_by_role("button",name="Load metadata").click()
    expect(page.locator('[data-testid="stDataFrame"]')).to_be_visible()
    page.get_by_role("button",name="Clear session / sign out").click()
    if os.getenv("MEDLUNA_JWT_SECRET"):
        page.get_by_role("button",name="Load metadata").click()
        expect(page.get_by_text("Authentication required or expired.")).to_be_visible()
    page.get_by_text("Analyze document",exact=True).first.click()
    expect(page.get_by_role("button",name="Export unverified JSON")).to_have_count(0)
    mobile=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    mobile.goto("http://127.0.0.1:8501")
    expect(mobile.get_by_role("heading",name="Medical document intelligence")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    expect(mobile.get_by_role("button",name="Check backend connection")).to_be_visible()
    mobile.get_by_role("button",name="Check backend connection").focus()
    expect(mobile.get_by_role("button",name="Check backend connection")).to_be_focused()
    mobile.keyboard.press("Enter")
    expect(mobile.get_by_text("Backend reachable")).to_be_visible()
    browser.close()
print("Real browser upload, API processing, preview and metadata history passed")
