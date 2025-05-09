import time
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def init_driver():
    options = Options()
    # Use a dedicated user profile for this script (change path if needed)
    options.add_argument(r"--user-data-dir=D:/selenium_profile")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("detach", True)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://web.whatsapp.com/")
    return driver

def wait_for_login(driver):
    print("📲 Waiting for WhatsApp login...")
    WebDriverWait(driver, 90).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='textbox'][contenteditable='true']"))
    )
    print("✅ Logged in successfully")

def open_archived(driver):
    try:
        print("📂 Looking for Archived Chats...")
        archived_btn = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "div[data-testid='chatlist-archive']"))
        )
        archived_btn.click()
        time.sleep(3)
        print("✅ Archived Chats Opened")
    except Exception as e:
        print("❌ Could not open Archived Chats:", e)

def get_archived_chats(driver):
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[aria-label='Archived chats']"))
        )
        pane = driver.find_element(By.CSS_SELECTOR, "div[aria-label='Archived chats']")

        # Scroll to load all archived chats
        last_height = 0
        while True:
            driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", pane)
            time.sleep(1)
            new_height = driver.execute_script("return arguments[0].scrollHeight", pane)
            if new_height == last_height:
                break
            last_height = new_height

        chat_cells = pane.find_elements(By.CSS_SELECTOR, "div[data-testid='cell-frame-container']")
        print(f"💬 Found {len(chat_cells)} archived chat(s)")

        data = []
        for cell in chat_cells:
            try:
                name = cell.find_element(By.CSS_SELECTOR, "span[dir='auto']").text
                if name:
                    data.append({"name": name})
            except Exception:
                continue

        return data
    except Exception as e:
        print("❌ Failed to extract archived chats:", e)
        return []

def save_to_csv(data, filename="archived_chats.csv"):
    if not data:
        print("⚠️ No data to save.")
        return

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    print(f"✅ Saved {len(data)} chats to {filename}")

def main():
    driver = init_driver()
    try:
        wait_for_login(driver)
        open_archived(driver)
        data = get_archived_chats(driver)
        save_to_csv(data)
    finally:
        print("🛑 Closing browser in 5 seconds...")
        time.sleep(5)
        driver.quit()

if __name__ == "__main__":
    main()
