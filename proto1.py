import os
import time
import csv
import sys
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.microsoft import EdgeChromiumDriverManager

def scrape_yesterday_summary(url):
    print("Setting up Edge profile...")
    options = Options()
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    profile_path = os.path.join(current_dir, "Stockbit_Edge_Profile")
    options.add_argument(f"user-data-dir={profile_path}")
    
    options.add_argument('--window-size=1920,1080')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36')

    driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()), options=options)

    try:
        print(f"Navigating to {url}...")
        driver.get(url)
        wait = WebDriverWait(driver, 15)
        
        # Give the page a moment to render
        time.sleep(3)

        # =========================================================
        # 1. BULLETPROOF LOGIN DETECTION
        # =========================================================
        # Check if the "Login" button exists on the page
        login_buttons = driver.find_elements(By.XPATH, "//a[contains(@href, '/login')] | //button[contains(., 'Login')] | //p[contains(text(), 'Login')]")
        
        if login_buttons:
            print("\n⚠️ Not logged in! You must be logged in to see the Broker Summary.")
            print("👉 The browser is waiting for you to log in.")
            
            # The script will completely freeze here until you press Enter.
            # Take your time with the 2FA codes!
            input("👉 Please complete your login manually. Press ENTER here in the terminal ONLY WHEN you are fully logged in and see the dashboard...")
            
            print("✅ Resuming script...")
            driver.get(url)
            time.sleep(3)
        else:
            print("✅ Already logged in. Proceeding...")
        # =========================================================

        print("Waiting for Broker Summary widget to load...")
        summary_header = wait.until(
            EC.presence_of_element_located((
                By.XPATH, "//*[contains(text(), 'Broker Summary')] | //*[normalize-space()='Broker Summary']"
            ))
        )
        time.sleep(3)

        # Grab the parent widget containing the table
        widget = summary_header.find_element(
            By.XPATH, "./ancestor::div[contains(@class, 'widget') or contains(@class, 'card') or position()=last()]"
        )

        # =========================================================
        # 2. DATE NAVIGATION
        # =========================================================
        print("Clicking the '<' button to navigate to the previous date...")
        try:
            prev_btn = widget.find_element(
                By.XPATH, "(.//span[@aria-label='left' or contains(@class, 'left') or contains(@class, 'prev')] | .//*[text()='<'] | .//*[name()='svg' and contains(@class, 'left')])[1]"
            )
            
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", prev_btn)
            time.sleep(1)
            
            driver.execute_script("arguments[0].click();", prev_btn)
            
            print("✅ Clicked successfully! Waiting 4 seconds for yesterday's data to load...")
            time.sleep(4)
            
            summary_header = driver.find_element(
                By.XPATH, "//*[contains(text(), 'Broker Summary')] | //*[normalize-space()='Broker Summary']"
            )
            widget = summary_header.find_element(
                By.XPATH, "./ancestor::div[contains(@class, 'widget') or contains(@class, 'card') or position()=last()]"
            )
        except Exception as e:
            print(f"⚠️ Warning: Could not find or click the previous date button. Scraping current view instead.")
        # =========================================================

        # Take HTML snapshot of the table
        print("Taking HTML snapshot of the table...")
        static_html = widget.get_attribute('outerHTML')

        # Parse the static HTML string
        soup = BeautifulSoup(static_html, 'html.parser')
        rows = soup.select("tr, div.row, div.table-row")

        table_data = [["BY", "B.val", "B.lot", "B.avg", "SL", "S.val", "S.lot", "S.avg"]]

        for row in rows:
            row_vals = list(row.stripped_strings)
            
            if len(row_vals) >= 8 and row_vals[0] != "BY":
                
                # Filter out the historical date section at the bottom
                if len(row_vals[0]) > 2:
                    break
                    
                table_data.append(row_vals[:8])

        if len(table_data) > 1:
            print("\n✅ --- SCRAPED BROKER SUMMARY DATA (CSV) ---\n")
            writer = csv.writer(sys.stdout)
            writer.writerows(table_data)
            print("\n-------------------------------------------\n")
        else:
            print("\n❌ Found the table, but the rows were empty.")

    except Exception as e:
        print(f"\n❌ Error during scraping: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    target_url = "https://stockbit.com/symbol/TPIA"
    scrape_yesterday_summary(target_url)