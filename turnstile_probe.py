import time, json, requests
from playwright.sync_api import sync_playwright
EMAIL='console2@northwindlabs.abrdns.com'
COMPANY='Northwind Labs'
print('IPCHECK', requests.get('https://api.ipify.org', timeout=15).text, flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=False, args=['--no-sandbox','--disable-dev-shm-usage','--disable-blink-features=AutomationControlled'])
    ctx=browser.new_context(viewport={'width':1366,'height':900})
    page=ctx.new_page()
    page.goto('https://console.doit.com/trial', wait_until='domcontentloaded', timeout=60000)
    time.sleep(3)
    tok=''
    for i in range(45):
        time.sleep(2)
        try: tok=page.eval_on_selector('input[name="cf-turnstile-response"]','e=>e.value')
        except Exception: tok=''
        print('WAIT',i*2,len(tok),flush=True)
        if tok: break
    if not tok:
        print('NO_TURNSTILE',flush=True)
        try: print('PAGE_TEXT',page.inner_text('body')[:500].replace('\n',' | '),flush=True)
        except Exception: pass
        browser.close(); raise SystemExit(2)
    page.fill('input[name="companyName"]', COMPANY)
    page.fill('input[name="email"]', EMAIL)
    cb=page.query_selector('input[name="acceptTerms"]')
    if cb and not cb.is_checked(): cb.check()
    with page.expect_response(lambda r: '/api/signup/v1/requests' in r.url and r.request.method=='POST', timeout=30000) as ri:
        page.click('button[type="submit"]')
    r=ri.value
    print('SIGNUP_STATUS',r.status,flush=True)
    print('SIGNUP_BODY',r.text()[:3000],flush=True)
    browser.close()
