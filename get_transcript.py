# get_transcript.py

from playwright.sync_api import sync_playwright
import keyring, pyotp, time
from pathlib import Path
from datetime import datetime

stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
OUT = Path.home() / "Downloads" / f"cuny_transcript_{stamp}.pdf"

user = keyring.get_password("cuny", "username")
pw = keyring.get_password("cuny", "password")
totp = pyotp.TOTP(keyring.get_password("cuny", "totp_secret"))

college = "John Jay College of Criminal"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context()
    page = ctx.new_page()
    page.goto("https://home.cunyfirst.cuny.edu")

    # --- Login (only runs if the session expired) ---
    if page.locator("input[autocomplete=username]").count():
        page.get_by_role("textbox", name="CUNY Login").fill(user)
        page.get_by_role("textbox", name="Password").fill(pw)
        page.get_by_role("button", name="Log in").click()

        # avoid submitting a code that's about to expire
        if totp.interval - (time.time() % totp.interval) < 3:
            time.sleep(4)

        page.get_by_role("textbox", name="Enter TOTP from the").fill(totp.now())
        page.get_by_role("button", name="Verify").click()

    # Student Center -> Graduation and Transcript -> college
    page.get_by_role("link", name="Student Center").click()
    page.get_by_role("link", name="Graduation and Transcript").click()
    page.get_by_role("link", name=college).click()

    # --- Capture the PDF during the one and only request ---
    pdf_bytes = []

    def capture(route):
        resp = route.fetch()  # performs the request exactly once
        if "application/pdf" in resp.headers.get("content-type", ""):
            pdf_bytes.append(resp.body())
        route.fulfill(response=resp)  # hand it to the popup unchanged

    ctx.route("**/*", capture)

    with page.expect_popup() as popup_info:
        page.get_by_role("button", name="Submit").click()
    popup = popup_info.value

    # Wait for the PDF (up to 30s). Use page.wait_for_timeout, NOT time.sleep:
    # in the sync API, handlers only run while Playwright is waiting.
    for _ in range(60):
        if pdf_bytes:
            break
        page.wait_for_timeout(500)

    ctx.unroute("**/*", capture)

    if not pdf_bytes:
        raise RuntimeError(f"No PDF captured. Popup URL: {popup.url}")

    OUT.write_bytes(pdf_bytes[-1])
    print("Saved:", OUT, f"({len(pdf_bytes[-1])} bytes)")

    popup.close()
    ctx.close()
    browser.close()
