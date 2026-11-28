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
with pymupdf.open() as doc:
    page=doc.new_page()
    page.insert_text((72,72),"Laboratory Report\nHemoglobin: 12 g/dL")
    raw=doc.tobytes()
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":1440,"height":900})
    page.goto("http://127.0.0.1:8501")
    page.get_by_text("Analyze document",exact=True).first.click()
    page.locator('input[type=file]').set_input_files({"name":"synthetic.pdf","mimeType":"application/pdf","buffer":raw})
    page.get_by_text("I confirm this is synthetic or approved de-identified data.",exact=True).click()
    page.get_by_role("button",name="Analyze document",exact=True).click()
    expect(page.get_by_text("Human review required. Extracted values may be incorrect.")).to_be_visible(timeout=120000)
    page.get_by_role("tab",name="Source & tables").click()
    expect(page.get_by_text("Original PDF page",exact=True)).to_be_visible()
    page.get_by_text("Document history",exact=True).first.click()
    page.get_by_role("button",name="Load metadata").click()
    expect(page.locator('[data-testid="stDataFrame"]')).to_be_visible()
    browser.close()
print("Real browser upload, API processing, preview and metadata history passed")
