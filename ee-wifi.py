import subprocess
import time
import requests
import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# Configuration
EE_USERNAME = "my.address@email.com"
EE_PASSWORD = "my_password"
TARGET_SSID = "EE WiFi"
LOGIN_CHECK_URL = "http://captive.apple.com"  # Used to detect captive portal
CHECK_INTERVAL = 10 # In seconds

class WifiManager:
    """
    A class to manage Wi-Fi connections on Windows using netsh commands.
    """
    def __init__(self, interface_name="WiFi"):
        """
        Initialize the Wi-Fi manager.
        :param interface_name: The name of your Wi-Fi interface.
                                Default is 'WiFi'. Find yours with 'netsh wlan show interfaces'.
        """
        self.interface = interface_name

    def run_cmd(self, command):
        """Helper function to run a shell command and return the result."""
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            return result
        except subprocess.TimeoutExpired:
            print(f"Command timed out: {command}")
            return None
        except Exception as e:
            print(f"Unexpected error running command: {e}")
            return None

    def disconnect(self):
        """Disconnects from the currently connected Wi-Fi network."""
        command = f'netsh wlan disconnect interface="{self.interface}"'
        print(f"Disconnecting from Wi-Fi on '{self.interface}'...")
        result = self.run_cmd(command)

        if result and result.returncode == 0:
            print("✓ Disconnect command successful.")
            # Small delay to let the interface update its state
            time.sleep(2)
            return True
        else:
            print("✗ Disconnect failed.")
            if result:
                if result.stdout: print("Output:", result.stdout)
                if result.stderr: print("Error Detail:", result.stderr)
            return False

    def connect(self, ssid_name):
        """
        Connects to a saved Wi-Fi network by its SSID.
        :param ssid_name: The name (SSID) of the network to connect to.
                          Must be a saved profile.
        """
        command = f'netsh wlan connect name="{ssid_name}" interface="{self.interface}"'
        print(f"Connecting to '{ssid_name}' on '{self.interface}'...")
        result = self.run_cmd(command)

        if result and result.returncode == 0:
            print(f"✓ Connect command to '{ssid_name}' successful.")
            # Wait for connection to establish
            time.sleep(3)
            return True
        else:
            print(f"✗ Connect to '{ssid_name}' failed.")
            if result:
                if result.stdout: print("Output:", result.stdout)
                if result.stderr: print("Error Detail:", result.stderr)
            return False

def is_windows():
    return platform.system() == 'Windows'


def run_command(command):
    """Execute shell command"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)


def get_current_ssid():
    """Get current connected WiFi SSID"""
    if is_windows():
	    # A void location
        cmd = 'powershell -Command "(Get-NetConnectionProfile).Name"'
        code, out, err = run_command(cmd)
        if code == 0:
            for line in out.split('\n'):
                if TARGET_SSID in line:
                    return line.strip()
        cmd = 'netsh wlan show interfaces | findstr "SSID"'
        code, out, err = run_command(cmd)
        if code == 0 and "SSID" in out:
            for line in out.split('\n'):
                if "SSID" in line and "BSSID" not in line:
                    return line.split(":")[1].strip()
    else:
        print("⚠️ OS not supported")

    return None


def check_internet_connection():
    """Check if we have active internet connection (not just captive portal)"""
    test_urls = [
        "http://1.1.1.1",
        "http://8.8.8.8",
        "http://www.google.com",
        "http://www.apple.com"
    ]

    for url in test_urls:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                content = response.text.lower()
                if any(word in content for word in ['login', 'sign in', 'captive', 'wifi', 'hotspot', 'redirect']):
                    continue
                return True
        except requests.exceptions.RequestException:
            continue
    return False


def detect_captive_portal():
    """Check if we're being redirected to captive portal"""
    try:
        response = requests.get(LOGIN_CHECK_URL, timeout=5, allow_redirects=True)
        final_url = response.url.lower()
        captive_keywords = ['login', 'signin', 'captive', 'portal', 'hotspot', 'wifi', 'ee-wifi', 'authentication']

        if any(keyword in final_url for keyword in captive_keywords):
            return True, final_url

        content = response.text.lower()
        if any(keyword in content for keyword in ['welcome to ee wifi', 'log in now', 'captive portal', 'enter password']):
            return True, final_url

        if len(response.text) < 5000:
            return True, final_url

    except requests.exceptions.RequestException:
        return True, None

    return False, None


def wait_for_captive_portal_redirect(max_wait=60):
    print("Waiting for captive portal redirect...")

    for i in range(max_wait // 2):
        captive, url = detect_captive_portal()
        if captive:
            print(f"Captive portal detected at: {url}")
            return url

        try:
            response = requests.get("http://example.com", timeout=2)
            if response.status_code in [200, 302]:
                if "login" in response.url.lower() or "ee-wifi" in response.url.lower():
                    return response.url
        except:
            pass

        print(f"Waiting... ({i*2}s/{max_wait}s)")
        time.sleep(2)

    print("No captive portal detected, trying common URLs...")

    common_urls = [
        "http://ee-wifi.ee.co.uk",
        "http://captive.apple.com",
        "http://www.msftconnecttest.com/redirect",
        "http://connectivitycheck.gstatic.com/generate_204"
    ]

    for url in common_urls:
        try:
            response = requests.get(url, timeout=3, allow_redirects=True)
            if "ee-wifi" in response.url.lower():
                return response.url
        except:
            continue

    return None


def setup_selenium():

    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")

    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    except Exception as e:
        print(f"Failed to setup Selenium: {e}")
        return None

def reset_wifi_adapter():
    """Turn WiFi off and on again depending on the OS."""
    print("🔧 Resetting WiFi adapter...")

    try:
        if is_windows():
            # Disable WiFi
            wifi = WifiManager()
            wifi.disconnect()
            time.sleep(1)
            # Enable WiFi
            wifi.connect(TARGET_SSID)
            time.sleep(3)

        else:
            print("⚠️ OS not supported")
            return False

        print("🔁 WiFi reset complete.")
        return True

    except Exception as e:
        print(f"⚠️ WiFi reset failed: {e}")
        return False


def login_to_ee_portal(driver, portal_url):
    print(f"Navigating to portal: {portal_url}")

    try:
        driver.get(portal_url)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        print(f"Page loaded: {driver.title}")
        driver.save_screenshot("portal_screenshot.png")

        # --- HANDLE COOKIE BANNER ---
        try:
            print("Checking for cookie banner...")
            cookie_buttons = driver.find_elements(
                By.XPATH,
                "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'accept') or "
                "contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'agree') or "
                "contains(@id, 'cookie') or contains(@class, 'cookie')]"
            )
            if cookie_buttons:
                print(f"Found cookie banner ({len(cookie_buttons)} buttons). Clicking first match...")
                driver.execute_script("arguments[0].click();", cookie_buttons[0])
                time.sleep(1)
            else:
                print("No cookie banner found.")
        except Exception as e:
            print(f"Cookie banner handling failed: {e}")

        # Strategy 1: login button
        try:
            login_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.ID, "customer-login"))
            )
            login_button.click()
            print("Clicked login button")
            time.sleep(2)
        except:
            print("Login button not found, trying other methods...")

        forms = driver.find_elements(By.TAG_NAME, "form")
        print(f"Found {len(forms)} forms on page")

        login_successful = False

        # Strategy 2: voucher form
        try:
            wifi_voucher_tab = driver.find_element(By.ID, "customer-login-wifi")
            wifi_voucher_tab.click()
            time.sleep(1)

            username_field = driver.find_element(By.ID, "inputUsername-wifi")
            password_field = driver.find_element(By.ID, "password-wifi")

            username_field.clear()
            username_field.send_keys(EE_USERNAME)
            password_field.clear()
            password_field.send_keys(EE_PASSWORD)

            submit_button = driver.find_element(By.ID, "submit-wifi")
            submit_button.click()

            print("Submitted login form")
            login_successful = True

        except Exception as e:
            print(f"WiFi Voucher form not found: {e}")

        # Strategy 3: generic form
        if not login_successful:
            for form in forms:
                try:
                    username_fields = form.find_elements(
                        By.CSS_SELECTOR,
                        "input[type='text'], input[type='email'], "
                        "input[name*='user'], input[name*='login'], "
                        "input[id*='user'], input[id*='login']"
                    )
                    password_fields = form.find_elements(By.CSS_SELECTOR, "input[type='password']")

                    if username_fields and password_fields:
                        username_fields[0].clear()
                        username_fields[0].send_keys(EE_USERNAME)
                        password_fields[0].clear()
                        password_fields[0].send_keys(EE_PASSWORD)

                        submit_buttons = form.find_elements(
                            By.CSS_SELECTOR,
                            "input[type='submit'], button[type='submit']"
                        )

                        if submit_buttons:
                            submit_buttons[0].click()
                            print("Submitted via generic form")
                            login_successful = True
                            break
                except:
                    pass

        print("Waiting for login to complete...")
        time.sleep(5)

        current_url = driver.current_url.lower()
        page_source = driver.page_source.lower()

        if any(word in page_source for word in ["success", "welcome", "connected"]):
            print("Login appears successful!")
            return True

        if any(word in current_url for word in ["loggedin", "connected", "success"]):
            print("Redirected to success page!")
            return True

        print("Login status uncertain")
        driver.save_screenshot("after_login.png")
        return False

    except Exception as e:
        print(f"Error during login: {e}")
        return False


def monitor_internet_connection():
    print("=== EE WiFi Auto-Login Monitor ===\n")
    print("Monitoring internet connection...")
    print(f"Target SSID: {TARGET_SSID}")
    print(f"Username: {EE_USERNAME}")
    print("Press Ctrl+C to stop\n")

    last_ssid = None
    login_attempts = 0
    max_login_attempts = 3

    while True:
        try:
            current_ssid = get_current_ssid()

            if current_ssid != last_ssid:
                print(f"Connected to: {current_ssid}" if current_ssid else "Not connected to WiFi")
                last_ssid = current_ssid

            if current_ssid == TARGET_SSID:
                if check_internet_connection():
                    print(f"{time.strftime('%H:%M:%S')} - Internet OK")
                    login_attempts = 0
                else:
                    print(f"{time.strftime('%H:%M:%S')} - Internet DOWN")
                    # FIRST: Reset WiFi adapter
                    print("Attempting WiFi reset before login...")
                    reset_wifi_adapter()

                    # Wait for reconnection
                    time.sleep(1)

                    captive, portal_url = detect_captive_portal()

                    if captive and login_attempts < max_login_attempts:
                        print("Captive portal detected. Attempting login...")

                        if not portal_url:
                            portal_url = wait_for_captive_portal_redirect()

                        if portal_url:
                            driver = setup_selenium()
                            if driver:
                                try:
                                    success = login_to_ee_portal(driver, portal_url)
                                    login_attempts += 1

                                    print("Waiting 10 seconds to check connection...")
                                    time.sleep(10)

                                    if check_internet_connection():
                                        print("Internet restored!")
                                    else:
                                        print("Still no internet after login attempt")

                                finally:
                                    driver.quit()
                                    time.sleep(5)
                        else:
                            print("Could not find portal URL")
                    else:
                        if login_attempts >= max_login_attempts:
                            print("Max login attempts reached. Waiting...")
                            time.sleep(300)
                            login_attempts = 0
                        else:
                            print("No captive portal detected")

            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            print("\nMonitoring stopped by user")
            break
        except Exception as e:
            print(f"Error in monitoring: {e}")
            time.sleep(10)

if __name__ == "__main__":
    try:
        monitor_internet_connection()
    except KeyboardInterrupt:
        print("\nProgram terminated by user")
    except Exception as e:
        print(f"Unexpected error: {e}")
