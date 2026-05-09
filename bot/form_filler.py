import time
from playwright.sync_api import Page

class FormFiller:
    def __init__(self, page: Page, profile: dict):
        self.page = page
        self.profile = profile

    def apply_to_current_job(self):
        """
        Assumes we are on a job page with an 'Easy Apply' button.
        """
        clicked = False
        
        # LinkedIn changes the button classes rapidly. We will aggressively check multiple patterns.
        # We also specifically look inside the right-hand panel (.job-view-layout) to avoid clicking badges on the cards.
        job_pane = self.page.locator(".job-view-layout")
        if job_pane.count() == 0:
            job_pane = self.page  # Fallback to entire page if class changed
            
        possible_locators = [
            job_pane.locator("button.jobs-apply-button"),
            job_pane.locator("button.jobs-apply-button--top-card"),
            job_pane.locator("button:has-text('Easy Apply')"),
            job_pane.locator("button:has-text('Easy apply')"),
        ]

        for locator in possible_locators:
            if locator.count() > 0:
                try:
                    locator.first.click()
                    clicked = True
                    print("[DEBUG] Successfully clicked Easy Apply!")
                    break
                except Exception as e:
                    print(f"[DEBUG] Failed to click locator: {e}")
                    
        if clicked:
            time.sleep(3)
            self._handle_form_steps()
        else:
            print("No Easy Apply button found on this job. Moving to next.")
            try:
                print("--- DEBUG HTML START ---")
                html = job_pane.inner_html()
                # Print the middle part of HTML or parts that look like buttons
                print(html[:1000]) 
                print("... [Truncated] ...")
                print(html[-1000:])
                print("--- DEBUG HTML END ---")
            except:
                pass

    def _handle_form_steps(self):
        """
        Iterates through the form steps iteratively until 'Submit application' is found.
        """
        max_steps = 10
        step_count = 0
        
        while step_count < max_steps:
            # Try to find submit button
            submit_btn = self.page.locator("button[aria-label='Submit application']")
            if submit_btn.is_visible():
                print("Found Submit Application! (Dry Run: Not clicking)")
                # submit_btn.click() 
                break

            # Try to find next button
            next_btn = self.page.locator("button[aria-label='Continue to next step']")
            if next_btn.is_visible():
                print("Clicking Next...")
                next_btn.click()
                time.sleep(1)
            else:
                review_btn = self.page.locator("button[aria-label='Review your application']")
                if review_btn.is_visible():
                    print("Clicking Review...")
                    review_btn.click()
                    time.sleep(1)
                else:
                    print("Could not find Next or Submit button. Exiting form.")
                    break
            
            step_count += 1
            
        # Close the modal if it's still open (for dry run or exiting)
        close_btn = self.page.locator("button[aria-label='Dismiss']")
        if close_btn.is_visible():
            close_btn.click()
            time.sleep(1)
            discard_btn = self.page.locator("button[data-control-name='discard_application_confirm_btn']")
            if discard_btn.is_visible():
                discard_btn.click()
