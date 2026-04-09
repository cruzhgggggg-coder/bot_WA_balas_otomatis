import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from selenium_stealth import stealth
import os

# ==============================================================================
# WA BOT V2.4: QUALITY & STABILITY UPDATE
# ==============================================================================

CONTACTS_FILE = "responded_contacts.txt"
PROFILE_DIR = "chrome_profile"

def load_responded_contacts():
    """Reads the list of contacts who have already been replied to."""
    if not os.path.exists(CONTACTS_FILE):
        return set()
    with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f if line.strip())

def add_responded_contact(contact_name):
    """Saves a contact name to the exclusion list."""
    with open(CONTACTS_FILE, "a", encoding="utf-8") as f:
        f.write(contact_name + "\n")

def print_audit_log(message, type="INFO"):
    timestamp = time.strftime("%H:%M:%S")
    prefix = f"[{timestamp}] [{type}] "
    print(f"{prefix}{message}")

def human_typing(element, text):
    """Turbo typing speed."""
    for char in text:
        element.send_keys(char)
        # Sangat cepat (hampir instan)
        time.sleep(random.uniform(0.005, 0.02))

def setup_driver():
    print_audit_log("Initializing Stable Stealth Engine (Persistent Session)...")
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    
    # Persistensi Sesi: Menyimpan login agar tidak perlu scan QR setiap saat
    script_dir = os.path.dirname(os.path.abspath(__file__))
    profile_path = os.path.join(script_dir, PROFILE_DIR)
    options.add_argument(f"--user-data-dir={profile_path}")
    
    # Menjalankan Chrome secara standar
    driver = webdriver.Chrome(options=options)

    # Mengaktifkan fitur Stealth agar tidak terdeteksi sebagai bot
    stealth(driver,
        languages=["en-US", "en"],
        vendor="Google Inc.",
        platform="Win32",
        webgl_vendor="Intel Inc.",
        renderer="Intel Iris OpenGL Engine",
        fix_hairline=True,
    )
    
    return driver

def auto_reply_bot(reply_message):
    driver = setup_driver()
    driver.get("https://web.whatsapp.com")
    
    print_audit_log("Awaiting Authentication... (Please scan QR if required)")
    
    try:
        # Tunggu sampai panel chat utama muncul
        WebDriverWait(driver, 120).until(
            EC.presence_of_element_located((By.XPATH, "//div[@id='pane-side']"))
        )
        print_audit_log("Authentication Verified. System Online.", "SUCCESS")
    except TimeoutException:
        print_audit_log("Authentication Timeout. System Shutting Down.", "ERROR")
        driver.quit()
        return

    print_audit_log(f"Auto-Reply Sequence Active: '{reply_message}'")
    
    # Load previously responded contacts
    responded_contacts = load_responded_contacts()
    print_audit_log(f"Loaded {len(responded_contacts)} already responded contact(s).")

    while True:
        try:
            # Selektor untuk badge chat baru/belum dibaca
            # WhatsApp sering update, jadi kita pakai selektor yang agak luas
            unread_xpath = "//span[contains(@aria-label, 'unread message')] | //span[contains(@aria-label, 'unread')] | //div[contains(@class, 'unread-count')]"
            
            unread_elements = driver.find_elements(By.XPATH, unread_xpath)
            
            if len(unread_elements) > 0:
                print_audit_log(f"Detected {len(unread_elements)} pending message(s). Processing...")
                
                for i in range(min(len(unread_elements), 3)):
                    try:
                        # Refresh list 
                        unread_elements = driver.find_elements(By.XPATH, unread_xpath)
                        chat_dot = unread_elements[i]
                        
                        # QUALITY FIX: Ambil nama dari elemen induk (chat list) secara langsung
                        contact_name = "Unknown"
                        try:
                            # Mencoba mencari elemen nama relatif terhadap dot unread
                            # Biasanya nama ada di elemen span dengan title di dalam row yang sama
                            parent_row_xpath = "./ancestor::div[@role='row']"
                            parent_row = chat_dot.find_element(By.XPATH, parent_row_xpath)
                            name_xpath = ".//span[@title]"
                            name_element = parent_row.find_element(By.XPATH, name_xpath)
                            contact_name = name_element.get_attribute("title")
                        except:
                            pass

                        # Interaction: click to open
                        driver.execute_script("arguments[0].scrollIntoView();", chat_dot)
                        time.sleep(0.2) 
                        chat_dot.click()
                        
                        # Fallback: Jika di list gagal, coba di header (tunggu sebentar)
                        if contact_name == "Unknown":
                            try:
                                header_name_xpath = "//header//span[@title]"
                                name_el = WebDriverWait(driver, 2).until(
                                    EC.presence_of_element_located((By.XPATH, header_name_xpath))
                                )
                                contact_name = name_el.get_attribute("title") or name_el.text
                            except:
                                pass

                        if contact_name != "Unknown" and contact_name in responded_contacts:
                            print_audit_log(f"Contact '{contact_name}' already replied. Marking as read...", "SKIP")
                            time.sleep(1.5) # Jeda agar WA menandai sebagai 'read'
                            continue
                            
                        print_audit_log(f"Processing chat from: '{contact_name}'")
                        
                        # Quick input box acquisition
                        input_box = None
                        try:
                            # WhatsApp changed its selector structure recently. We try multiple paths.
                            input_xpath = (
                                "//div[@title='Type a message'] | "
                                "//div[@contenteditable='true'][@data-tab='10'] | "
                                "//div[@role='textbox'][@aria-label='Type a message'] | "
                                "//*[@id='main']//div[@contenteditable='true']"
                            )
                            input_box = WebDriverWait(driver, 5).until(
                                EC.element_to_be_clickable((By.XPATH, input_xpath))
                            )
                        except TimeoutException:
                            print_audit_log(f"Failed to find input box for {contact_name}. Trying active element fallback...", "WARNING")
                            # Fallback: Switch to currently active element (often the input box after chat click)
                            active_elem = driver.switch_to.active_element
                            if active_elem and active_elem.tag_name in ["div", "input"]:
                                input_box = active_elem
                            else:
                                print_audit_log(f"Cannot type message to {contact_name}, skipping...", "ERROR")
                                continue
                        
                        # Beri jeda kecil agar terlihat alami
                        time.sleep(random.uniform(0.8, 1.5))
                        
                        print_audit_log(f"Replying to '{contact_name}'...")
                        human_typing(input_box, reply_message)
                        
                        # Send
                        time.sleep(0.5)
                        input_box.send_keys(Keys.ENTER)
                        
                        # Hanya simpan jika nama valid
                        if contact_name != "Unknown":
                            responded_contacts.add(contact_name)
                            add_responded_contact(contact_name)
                        
                        print_audit_log(f"Response sent to '{contact_name}'.", "SUCCESS")
                        time.sleep(1.5)
                        
                    except (StaleElementReferenceException, IndexError, TimeoutException):
                        continue
            
            # Scan refresh
            time.sleep(random.uniform(3, 5))
            
        except KeyboardInterrupt:
            print_audit_log("Manual shutdown initialized.", "SHUTDOWN")
            break
        except Exception as e:
            print_audit_log(f"System Fault: {e}", "CRITICAL")
            time.sleep(5)

if __name__ == "__main__":
    print("\n" + "="*50)
    print("      WHATSAPP AUTO-PILOT V2.1 (STABLE)")
    print("="*50 + "\n")
    
    default_msg = "Halo! Maaf sedang tidak standby. Pesan Anda sudah diterima dan akan saya balas secara manual segera."
    pesan = input(f"Masukkan pesan balasan (Default: {default_msg}):\n> ")
    
    if not pesan.strip():
        pesan = default_msg
        
    auto_reply_bot(pesan)
