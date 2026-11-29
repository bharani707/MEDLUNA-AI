import os
import secrets
import time
import jwt
import httpx
from playwright.sync_api import sync_playwright

base="http://127.0.0.1:3000"
api="http://127.0.0.1:8000"
password=secrets.token_urlsafe(24)
username="syntheticoperator"
assert httpx.post(api+"/v1/auth/register",data={"username":username,"password":password}).status_code==200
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
    assert page.request.get(base+"/api/documents").status==200
    assert page.request.post(base+"/api/auth/logout",headers={"Origin":"https://example.invalid"}).status==403
    assert page.request.get(base+"/api/documents").status==200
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
