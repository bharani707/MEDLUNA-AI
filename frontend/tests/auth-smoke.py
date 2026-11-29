from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page()
    base="http://127.0.0.1:3000"
    page.goto(base+"/login")
    assert page.get_by_label("Username").is_visible()
    assert page.get_by_label("Password").get_attribute("type")=="password"
    assert page.request.get(base+"/api/documents").status==401
    for action in ("login","logout"):
        assert page.request.post(base+"/api/auth/"+action,headers={"Origin":"https://example.invalid"}).status==403
    assert page.request.post(base+"/api/auth/logout",headers={"Origin":base}).status==200
    assert page.request.get(base+"/api/documents").status==401
    browser.close()
