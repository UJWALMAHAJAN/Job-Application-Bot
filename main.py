import yaml
import time
from rich.console import Console
from playwright.sync_api import sync_playwright
from bot.browser import create_browser, save_browser_state
from bot.linkedin_scraper import LinkedInScraper
from bot.form_filler import FormFiller

console = Console()

def load_profile(path="config/profile.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

def manual_login():
    console.print("[yellow]Opening browser for manual login...[/yellow]")
    with sync_playwright() as p:
        browser, context = create_browser(p, headless=False)
        page = context.new_page()
        page.goto("https://www.linkedin.com/login")
        console.print("[bold cyan]Please log in manually in the browser window.[/bold cyan]")
        console.print("Once you have successfully logged in and are on the news feed, press Enter here.")
        input("Press Enter to save state and continue...")
        save_browser_state(context)
        browser.close()
        console.print("[green]State saved successfully![/green]")

def run_bot():
    profile = load_profile()
    console.print(f"[green]Loaded profile for {profile['personal_info']['first_name']}[/green]")
    console.print("[yellow]Starting job search bot...[/yellow]")
    
    with sync_playwright() as p:
        browser, context = create_browser(p, headless=False)  # keep headed for testing
        page = context.new_page()
        
        scraper = LinkedInScraper(page)
        
        keywords = profile['job_preferences']['titles'][0]
        location = profile['job_preferences']['locations'][0]
        
        console.print(f"[cyan]Searching for {keywords} in {location}[/cyan]")
        scraper.search_jobs(keywords, location)
        
        console.print("[cyan]Filtering by Easy Apply...[/cyan]")
        scraper.filter_easy_apply()
        
        time.sleep(3)
        job_listings = scraper.get_job_listings()
        console.print(f"[green]Found {len(job_listings)} jobs on the first page.[/green]")
        
        MAX_APPLICATIONS = 10
        applications_completed = 0
        
        if len(job_listings) > 0:
            console.print(f"[yellow]Attempting to apply to up to {MAX_APPLICATIONS} jobs (dry run)...[/yellow]")
            
            for index, job in enumerate(job_listings):
                if applications_completed >= MAX_APPLICATIONS:
                    console.print(f"[green]Reached the limit of {MAX_APPLICATIONS} applications. Stopping to prevent ban.[/green]")
                    break
                
                console.print(f"[cyan]Evaluating job #{index + 1}...[/cyan]")
                
                try:
                    job.scroll_into_view_if_needed()
                    job.click()
                    time.sleep(2)
                    
                    filler = FormFiller(page, profile)
                    filler.apply_to_current_job()
                    applications_completed += 1
                    
                    # Human-like delay between jobs
                    console.print("[cyan]Waiting a few seconds before the next job...[/cyan]")
                    time.sleep(5)
                except Exception as e:
                    console.print(f"[red]Error on job #{index + 1}: {e}[/red]")
                    continue
            
        console.print("[cyan]Dry run complete. Closing browser.[/cyan]")
        browser.close()

if __name__ == "__main__":
    console.print("=== Job Bot ===")
    console.print("1. Manual Login (Save session)")
    console.print("2. Run Bot (Dry Run)")
    
    choice = input("Enter your choice (1 or 2): ")
    if choice == "1":
        manual_login()
    elif choice == "2":
        run_bot()
    else:
        console.print("[red]Invalid choice[/red]")
