# save_session.py
import pickle
import time
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager

def save_stockbit_session():
    print("Launching Edge... Please log in to Stockbit in the opened browser window.")
    driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()))
    
    # 1. Open Stockbit Login Page
    driver.get("https://stockbit.com/login")
    
    # 2. Wait for you to complete the login
    input("\n👉 Log into your Stockbit account in the Edge browser, then press ENTER here in the terminal...\n")
    
    # 3. Save the login cookies to a file
    cookies = driver.get_cookies()
    with open("stockbit_cookies.pkl", "wb") as file:
        pickle.dump(cookies, file)
        
    print("✅ Session cookies saved successfully to 'stockbit_cookies.pkl'!")
    driver.quit()

if __name__ == "__main__":
    save_stockbit_session()