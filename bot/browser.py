import os
from playwright.sync_api import sync_playwright

def create_browser(p, headless=False):
    """
    Launches browser and loads auth state if it exists.
    """
    browser = p.chromium.launch(headless=headless)
    context_args = {
        "viewport": {"width": 1280, "height": 800},
        "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    # Load session state if it exists to stay logged in
    state_file = "data/linkedin_state.json"
    if os.path.exists(state_file):
        context_args["storage_state"] = state_file

    context = browser.new_context(**context_args)
    return browser, context

def save_browser_state(context):
    """
    Saves auth cookies/tokens to disk.
    """
    os.makedirs("data", exist_ok=True)
    context.storage_state(path="data/linkedin_state.json")
    print("Browser state saved.")
