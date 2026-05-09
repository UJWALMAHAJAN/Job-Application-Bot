import time
import urllib.parse
from playwright.sync_api import Page, expect

class LinkedInScraper:
    def __init__(self, page: Page):
        self.page = page

    def search_jobs(self, keywords: str, location: str):
        """
        Navigates and searches for jobs on LinkedIn using direct URL parameters.
        """
        # We can pass the search terms and the "Easy Apply" filter directly in the URL
        # f_AL=true is the parameter for Easy Apply
        params = {
            "keywords": keywords,
            "location": location,
            "f_AL": "true" 
        }
        query_string = urllib.parse.urlencode(params)
        search_url = f"https://www.linkedin.com/jobs/search/?{query_string}"
        
        print(f"Navigating to search URL...")
        self.page.goto(search_url)
        time.sleep(5) # Wait for results to load
        
    def filter_easy_apply(self):
        """
        Activates the Easy Apply filter.
        """
        # The Easy Apply filter is now handled directly in the URL (f_AL=true),
        # so we don't need to click the flaky UI button anymore!
        pass

    def get_job_listings(self):
        """
        Returns a list of job card locators.
        """
        # Wait for the job list to load
        try:
            self.page.wait_for_selector("div.jobs-search-results-list", timeout=10000)
        except:
            pass  # If it fails, we fall back to just returning the locators directly
        
        # Use robust data attributes that LinkedIn applies to every job card
        return self.page.locator("li[data-occludable-job-id]").all()
