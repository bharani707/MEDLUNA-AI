import os
import secrets
import time
import jwt
import httpx
import fitz
from playwright.sync_api import sync_playwright

base="http://127.0.0.1:3000"
api="http://127.0.0.1:8000"
password=secrets.token_urlsafe(24)
username="syntheticoperator"
assert httpx.post(api+"/v1/auth/register",data={"username":username,"password":password}).status_code==200
other="syntheticsecond"
assert httpx.post(api+"/v1/auth/register",data={"username":other,"password":password}).status_code==200
def create_document(user):
    auth=httpx.post(api+"/v1/auth/login",data={"username":user,"password":password})
    assert auth.status_code==200
    headers={"Authorization":"Bearer "+auth.json()["access_token"]}
    with fitz.open() as doc:
        doc.new_page().insert_text((72,72),"Synthetic laboratory report\nHemoglobin: 12 g/dL\nReference range: 11-16 g/dL")
        data=doc.tobytes()
    response=httpx.post(api+"/v1/documents",headers=headers,files={"file":("synthetic.pdf",data,"application/pdf")},data={"approved":"true"},timeout=60)
    assert response.status_code==200
    return response.json()["id"],headers
own,own_headers=create_document(username)
foreign,foreign_headers=create_document(other)
assert own!=foreign
assert httpx.get(api+"/v1/documents/"+foreign,headers=own_headers).status_code==404
assert httpx.get(api+"/v1/documents/"+own,headers=foreign_headers).status_code==404
with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context()
    page=context.new_page()
    page.goto(base+"/login")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button",name="Sign in").click()
    page.wait_for_url(base+"/")
    cookie=next(c for c in context.cookies() if c["name"]=="medluna_session")
    assert cookie["httpOnly"] and cookie["sameSite"]=="Strict"
    assert 0 < cookie["expires"]-time.time() <= 900
    assert "medluna_session" not in page.evaluate("document.cookie")
    response=page.request.get(base+"/api/documents")
    assert response.status==200
    assert {row["id"] for row in response.json()}=={own}
    assert page.request.post(base+"/api/auth/logout",headers={"Origin":"https://example.invalid"}).status==403
    assert page.request.get(base+"/api/documents").status==200
    assert page.request.post(base+"/api/documents",headers={"Origin":"https://example.invalid"}).status==403
    with fitz.open() as doc:
        doc.new_page().insert_text((72,72),"Synthetic laboratory report\nHemoglobin: 13 g/dL\nReference range: 11-16 g/dL")
        payload=doc.tobytes()
    page.get_by_test_id("document-count").wait_for()
    from playwright.sync_api import expect
    expect(page.get_by_test_id("document-count")).to_have_text("1")
    page.get_by_label("Medical document").set_input_files({"name":"synthetic.pdf","mimeType":"application/pdf","buffer":payload})
    page.get_by_label("I confirm this is synthetic or approved de-identified material.").check()
    page.get_by_role("button",name="Process document").click()
    expect(page.get_by_text("Document processed. Human review required.")).to_be_visible(timeout=120000)
    expect(page.get_by_test_id("document-count")).to_have_text("2")
    expect(page.get_by_test_id("source-evidence")).to_contain_text("Hemoglobin: 13")
    expect(page.get_by_test_id("extracted-findings")).to_contain_text("13")
    expect(page.get_by_title("Local PDF preview")).to_have_attribute("sandbox","")
    with page.expect_download() as download:
        page.get_by_role("button",name="Export review JSON").click()
    import json
    with open(download.value.path(),encoding="utf-8") as stream:
        exported=json.load(stream)
    assert "Hemoglobin: 13" in exported["result"]["source_text"]
    page.get_by_role("button",name="Clear review").click()
    expect(page.get_by_test_id("source-evidence")).to_have_count(0)
    page.get_by_role("button",name="Sign out").click()
    page.wait_for_url(base+"/login")
    assert not any(c["name"]=="medluna_session" for c in context.cookies())
    assert page.request.get(base+"/api/documents").status==401
    now=int(time.time())
    expired=jwt.encode({"sub":username,"role":"operator","iat":now-901,"exp":now-1,"iss":"medluna-local","aud":"medluna-api"},os.environ["MEDLUNA_JWT_SECRET"],algorithm="HS256")
    context.add_cookies([{"name":"medluna_session","value":expired,"url":base,"httpOnly":True,"sameSite":"Strict"}])
    assert page.request.get(base+"/api/documents").status==401
    context.close()
    browser.close()
print("Real backend JWT integration passed")
