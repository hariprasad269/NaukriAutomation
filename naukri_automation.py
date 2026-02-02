import os
import time
import random
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class NaukriAutomation:
    def __init__(self):
        self.driver = None
        self.email = os.getenv('NAUKRI_EMAIL')
        self.password = os.getenv('NAUKRI_PASSWORD')
        self.name = os.getenv('NAUKRI_NAME', '')
        self.mobile = os.getenv('NAUKRI_MOBILE', '')
        self.date_input_count = 0  # Track number of date inputs encountered
        self.is_logged_in = False  # Track login status
        
        if not self.email or not self.password:
            raise ValueError("NAUKRI_EMAIL and NAUKRI_PASSWORD must be set in .env file")
    
    def setup_driver(self):
        """Setup Chrome driver with anti-detection measures"""
        chrome_options = Options()
        # Anti-detection measures
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Optional: run headless (comment out if you want to see the browser)
        # chrome_options.add_argument('--headless')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.driver.maximize_window()
    
    def check_browser_closed(self):
        """Check if browser is closed and stop script if it is"""
        try:
            # Try to get current URL - if browser is closed, this will raise an exception
            _ = self.driver.current_url
            return False
        except Exception as e:
            print("Browser appears to be closed. Stopping script...")
            return True
    
    def human_delay(self, min_sec=1, max_sec=3):
        """Random delay to mimic human behavior"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def handle_password_manager_popup(self):
        """Handle password manager popup that appears after login"""
        try:
            self.human_delay(1, 2)
            # Try to find and dismiss password manager popup
            # Common selectors for password manager popups
            popup_selectors = [
                "//button[contains(text(), 'Not now')]",
                "//button[contains(text(), 'Cancel')]",
                "//button[contains(text(), 'Ignore')]",
                "//button[contains(text(), 'Never')]",
                "//button[contains(@class, 'cancel')]",
                "//div[contains(@class, 'popup')]//button[contains(text(), 'Cancel')]",
                "//div[contains(@class, 'modal')]//button[contains(text(), 'Cancel')]"
            ]
            
            for selector in popup_selectors:
                try:
                    popup_button = self.driver.find_element(By.XPATH, selector)
                    if popup_button.is_displayed():
                        popup_button.click()
                        print("Dismissed password manager popup")
                        self.human_delay(1, 2)
                        return True
                except:
                    continue
            
            # Try pressing Escape key
            try:
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                print("Pressed Escape to dismiss popup")
                self.human_delay(1, 2)
            except:
                pass
            
            return False
        except Exception as e:
            print(f"Error handling password manager popup: {str(e)}")
            return False
    
    def check_if_logged_in(self):
        """Check if user is already logged in"""
        try:
            current_url = self.driver.current_url
            # Check if already on user dashboard/homepage
            if "mnjuser" in current_url or "naukri.com/mnjuser" in current_url:
                return True
            # Try to find user profile elements
            profile_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                "[class*='profile'], [id*='profile'], [class*='user'], [id*='user']")
            if profile_elements:
                return True
            return False
        except:
            return False
    
    def check_previously_applied_message(self):
        """Check if 'previously applied' message appears and handle it"""
        try:
            # Look for the message about previously applied
            message_elements = self.driver.find_elements(By.XPATH, 
                "//*[contains(text(), 'This company does not require you to apply again')] | "
                "//*[contains(text(), 'previously applied')] | "
                "//*[contains(text(), 'already applied')] | "
                "//*[contains(text(), 'have previously applied')]")
            
            if message_elements:
                for elem in message_elements:
                    if elem.is_displayed():
                        print("Found 'previously applied' message. Navigating back to recommended jobs...")
                        self.human_delay(1, 2)
                        # Navigate back to recommended jobs
                        self.navigate_to_recommended_jobs()
                        return True
            return False
        except:
            return False
    
    def login(self):
        """Login to Naukri - always performs login"""
        print("Navigating to login page...")
        self.driver.get("https://www.naukri.com/nlogin/login")
        self.human_delay(2, 4)
        
        try:
            # Find email input
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "usernameField"))
            )
            email_input.clear()
            for char in self.email:
                email_input.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            self.human_delay(1, 2)
            
            # Find password input
            password_input = self.driver.find_element(By.ID, "passwordField")
            password_input.clear()
            for char in self.password:
                password_input.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            self.human_delay(1, 2)
            
            # Click login button
            login_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login') or contains(@class, 'login')]")
            login_button.click()
            
            print("Login clicked, waiting for redirect...")
            self.human_delay(3, 5)
            
            # Handle password manager popup if it appears
            self.handle_password_manager_popup()
            
            # Check if login was successful (redirected to homepage)
            if "mnjuser/homepage" in self.driver.current_url or "naukri.com/mnjuser" in self.driver.current_url:
                print("Login successful!")
                self.is_logged_in = True
                return True
            else:
                print(f"Login may have failed. Current URL: {self.driver.current_url}")
                return False
                
        except Exception as e:
            print(f"Login error: {str(e)}")
            return False
    
    def navigate_to_recommended_jobs(self):
        """Navigate to recommended jobs page"""
        print("Navigating to recommended jobs...")
        
        # Check if browser is closed
        if self.check_browser_closed():
            return False
        
        # First go to homepage
        self.driver.get("https://www.naukri.com/mnjuser/homepage")
        self.human_delay(3, 5)
        
        # Check if browser is closed
        if self.check_browser_closed():
            return False
        
        try:
            # Find and click "View all" link
            view_all_link = WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, "//a[@href='/mnjuser/recommendedjobs']//span[contains(text(), 'View all')] | //a[@href='/mnjuser/recommendedjobs']"))
            )
            self.human_delay(1, 2)
            view_all_link.click()
            print("Clicked 'View all' link")
            self.human_delay(3, 5)
            
            # Check if browser is closed
            if self.check_browser_closed():
                return False
            
            return True
        except TimeoutException:
            print("Could not find 'View all' link. Trying direct navigation...")
            if self.check_browser_closed():
                return False
            self.driver.get("https://www.naukri.com/mnjuser/recommendedjobs")
            self.human_delay(3, 5)
            if self.check_browser_closed():
                return False
            return True
        except Exception as e:
            print(f"Error navigating to recommended jobs: {str(e)}")
            return False
    
    def is_checkbox_checked(self, checkbox_element):
        """Check if a checkbox is already checked/selected"""
        try:
            # Check the icon element inside the checkbox
            icon = checkbox_element.find_element(By.TAG_NAME, "i")
            classes = icon.get_attribute("class")
            
            # If it has checked-related classes, it's checked
            checked_indicators = ["naukicon-checkbox", "checked", "selected", "active"]
            unchecked_indicators = ["naukicon-ot-checkbox", "unchecked"]
            
            # Check for checked state
            for indicator in checked_indicators:
                if indicator in classes.lower():
                    return True
            
            # Check for unchecked state
            for indicator in unchecked_indicators:
                if indicator in classes.lower():
                    return False
            
            # Check parent container classes
            parent = checkbox_element.find_element(By.XPATH, "./..")
            parent_classes = parent.get_attribute("class") or ""
            if "checked" in parent_classes.lower() or "selected" in parent_classes.lower():
                return True
            
            # Default: assume unchecked if we can't determine
            return False
            
        except:
            # If we can't determine, assume unchecked
            return False
    
    def find_and_select_checkboxes(self, count=5):
        """Find and select checkboxes, scrolling if needed"""
        try:
            # Scroll to load more content
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            scroll_attempts = 0
            max_scrolls = 5
            
            while scroll_attempts < max_scrolls:
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                self.human_delay(1, 2)
                
                # Check if browser is closed
                if self.check_browser_closed():
                    return []
                
                # Check if new content loaded
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
                scroll_attempts += 1
            
            # Scroll back to top to start from beginning
            self.driver.execute_script("window.scrollTo(0, 0);")
            self.human_delay(1, 2)
            
            # Find all checkbox containers
            checkbox_containers = self.driver.find_elements(By.CSS_SELECTOR, 
                "div.dspIB.saveJobContainer.tuple-check-box, "
                "div.saveJobContainer.tuple-check-box, "
                "div.saveJobContainer")
            
            if not checkbox_containers:
                # Try alternative selectors
                checkbox_containers = self.driver.find_elements(By.XPATH, 
                    "//div[contains(@class, 'saveJobContainer')] | "
                    "//div[contains(@class, 'tuple-check-box')]")
            
            print(f"Found {len(checkbox_containers)} checkbox containers")
            
            # Select first N unselected checkboxes
            selected = []
            checked_ids = set()  # Track IDs of checked checkboxes to avoid re-checking
            
            for checkbox_container in checkbox_containers:
                if len(selected) >= count:
                    break
                
                try:
                    # Skip if we've already checked this one
                    checkbox_id = checkbox_container.get_attribute("id") or ""
                    if checkbox_id in checked_ids:
                        continue
                    
                    # Scroll to checkbox
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", checkbox_container)
                    self.human_delay(0.3, 0.5)
                    
                    # Check if checkbox is already checked
                    if self.is_checkbox_checked(checkbox_container):
                        print(f"Checkbox {len(selected) + 1} already checked, skipping...")
                        continue
                    
                    # Check if checkbox is visible and enabled
                    if not checkbox_container.is_displayed() or not checkbox_container.is_enabled():
                        continue
                    
                    # Click the checkbox to select it
                    try:
                        # Try clicking the icon element first
                        icon = checkbox_container.find_element(By.TAG_NAME, "i")
                        icon.click()
                    except:
                        # If icon click fails, click the container
                        checkbox_container.click()
                    
                    self.human_delay(0.5, 1)
                    
                    # Verify it's now checked
                    if self.is_checkbox_checked(checkbox_container):
                        selected.append(checkbox_container)
                        checked_ids.add(checkbox_id)
                        print(f"✓ Selected checkbox {len(selected)}/{count}")
                    else:
                        # If still not checked, try clicking again
                        print(f"Checkbox not checked after click, retrying...")
                        try:
                            checkbox_container.click()
                            self.human_delay(0.5, 1)
                            if self.is_checkbox_checked(checkbox_container):
                                selected.append(checkbox_container)
                                checked_ids.add(checkbox_id)
                                print(f"✓ Selected checkbox {len(selected)}/{count} (after retry)")
                        except:
                            print(f"Failed to select checkbox after retry")
                            continue
                    
                except Exception as e:
                    print(f"Error selecting checkbox: {str(e)}")
                    continue
            
            print(f"Successfully selected {len(selected)} checkboxes")
            return selected
            
        except Exception as e:
            print(f"Error finding checkboxes: {str(e)}")
            return []
    
    def switch_to_tab(self, tab_id):
        """Switch to a specific tab"""
        try:
            tab_element = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, f"//div[@id='{tab_id}'] | //div[contains(@class, 'tab-wrapper')][@id='{tab_id}']"))
            )
            tab_element.click()
            print(f"Switched to tab: {tab_id}")
            self.human_delay(2, 3)
            return True
        except Exception as e:
            print(f"Could not switch to tab {tab_id}: {str(e)}")
            return False
    
    def click_apply_button(self):
        """Click the apply button"""
        try:
            apply_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, 
                    "//span[contains(text(), 'You can select upto 5 jobs to apply')]/following::button | "
                    "//button[contains(text(), 'Apply')] | "
                    "//a[contains(text(), 'Apply')] | "
                    "//button[contains(@class, 'apply')]"))
            )
            apply_button.click()
            print("Clicked Apply button")
            self.human_delay(3, 5)
            return True
        except:
            # Try alternative selectors
            try:
                apply_btn = self.driver.find_element(By.XPATH, 
                    "//span[contains(text(), 'Apply')]/parent::button | "
                    "//span[contains(text(), 'Apply')]/parent::a")
                apply_btn.click()
                print("Clicked Apply button (alternative)")
                self.human_delay(3, 5)
                return True
            except:
                return False
    
    def select_and_apply_jobs(self, max_applications=50):
        """Select and apply jobs in batches of 5, switching tabs if needed"""
        total_applied = 0
        batch_size = 5
        
        tabs = ["profile", "apply", "preference", "similar_jobs"]
        current_tab_index = -1  # Start with -1 to check current page first
        
        print(f"Starting job application process. Target: {max_applications} applications")
        
        # Check if browser is closed
        if self.check_browser_closed():
            return False
        
        self.human_delay(2, 4)
        
        while total_applied < max_applications:
            print(f"\n=== Application batch (Total: {total_applied}/{max_applications}) ===")
            
            # Check if browser is closed
            if self.check_browser_closed():
                return False
            
            # Navigate back to recommended jobs page
            print("Navigating to recommended jobs page...")
            if not self.navigate_to_recommended_jobs():
                print("Failed to navigate to recommended jobs. Trying to continue...")
            
            if self.check_browser_closed():
                return False
            
            self.human_delay(2, 3)
            
            # Reset tab index for new search
            current_tab_index = -1
            
            # Try to find checkboxes on current page (recommended jobs)
            selected_checkboxes = self.find_and_select_checkboxes(batch_size)
            
            # If no checkboxes found, try switching tabs
            if not selected_checkboxes:
                print("No checkboxes found on current page. Switching tabs...")
                for tab_index, tab_id in enumerate(tabs):
                    if self.check_browser_closed():
                        return False
                    
                    print(f"Trying tab: {tab_id}")
                    tab_switched = self.switch_to_tab(tab_id)
                    
                    if tab_switched:
                        # Scroll to top of page
                        self.driver.execute_script("window.scrollTo(0, 0);")
                        self.human_delay(1, 2)
                        
                        # Try finding checkboxes again
                        selected_checkboxes = self.find_and_select_checkboxes(batch_size)
                        if selected_checkboxes:
                            current_tab_index = tab_index
                            break
            
            # If still no checkboxes, scroll to end
            if not selected_checkboxes:
                print("No checkboxes found. Scrolling to end of page...")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                self.human_delay(2, 3)
                selected_checkboxes = self.find_and_select_checkboxes(batch_size)
            
            # If still no checkboxes found after checking all tabs and scrolling, close browser and exit
            if not selected_checkboxes:
                print("No checkboxes found after checking all tabs and scrolling. Closing browser...")
                if self.driver:
                    self.driver.quit()
                return False
            
            # Click apply button if we have selected checkboxes
            if selected_checkboxes:
                if self.check_browser_closed():
                    return False
                
                # Verify we have exactly 5 checkboxes selected before applying
                if len(selected_checkboxes) < batch_size:
                    print(f"Warning: Only {len(selected_checkboxes)} checkboxes selected, expected {batch_size}")
                    # Try to find more checkboxes
                    remaining_needed = batch_size - len(selected_checkboxes)
                    additional_checkboxes = self.find_and_select_checkboxes(remaining_needed)
                    if additional_checkboxes:
                        selected_checkboxes.extend(additional_checkboxes)
                        print(f"Found {len(additional_checkboxes)} more checkboxes. Total: {len(selected_checkboxes)}")
                
                # Only proceed if we have at least some checkboxes selected
                if len(selected_checkboxes) > 0:
                    print(f"Clicking Apply button with {len(selected_checkboxes)} checkboxes selected...")
                    if self.click_apply_button():
                        if self.check_browser_closed():
                            return False
                        
                        # Complete application flow
                        application_success = self.complete_application_flow()
                        
                        # Check for "previously applied" message after application flow
                        if self.check_previously_applied_message():
                            print("Found 'previously applied' message after application. Continuing...")
                            total_applied += len(selected_checkboxes)
                            print(f"Total applications so far: {total_applied}/{max_applications}")
                            self.human_delay(2, 3)
                            continue
                        
                        if application_success:
                            # Check for success messages
                            try:
                                success_found = False
                                success_elements = self.driver.find_elements(By.XPATH, 
                                    "//*[contains(text(), 'Your application was successful')] | "
                                    "//*[contains(text(), 'application was successful')] | "
                                    "//*[contains(text(), 'Applied')]")
                                for elem in success_elements:
                                    if elem.is_displayed():
                                        success_found = True
                                        break
                                
                                if success_found:
                                    print("Application successful! Moving back to recommended jobs...")
                                    total_applied += len(selected_checkboxes)
                                    print(f"Total applications so far: {total_applied}/{max_applications}")
                                    
                                    # Navigate back to recommended jobs for next batch
                                    self.navigate_to_recommended_jobs()
                                    self.human_delay(2, 3)
                                    continue
                            except:
                                pass
                            
                            # If no explicit success message but flow completed, assume success
                            total_applied += len(selected_checkboxes)
                            print(f"Total applications so far: {total_applied}/{max_applications}")
                            
                            # Navigate back to recommended jobs for next batch
                            self.navigate_to_recommended_jobs()
                            self.human_delay(2, 3)
                        else:
                            print("Application flow did not complete successfully")
                            # Still check for previously applied message
                            if self.check_previously_applied_message():
                                print("Found 'previously applied' message. Continuing...")
                                total_applied += len(selected_checkboxes)
                                print(f"Total applications so far: {total_applied}/{max_applications}")
                                self.human_delay(2, 3)
                                continue
                    else:
                        print("Could not find Apply button. Continuing...")
            
            # Small delay between batches
            self.human_delay(2, 3)
        
        print(f"\nCompleted application process. Total applications: {total_applied}")
        return True
    
    def handle_date_calendar(self):
        """Handle date calendar input - year only: 2026, month+year: Jan 2026, full date: 30 Jan 2026"""
        # Check if browser is closed
        if self.check_browser_closed():
            return False
        
        try:
            # Look for date input fields
            date_inputs = self.driver.find_elements(By.CSS_SELECTOR, 
                "input[type='date'], input[type='text'][placeholder*='date'], input[placeholder*='Date'], "
                ".datepicker, .calendar-input, [class*='date'], [id*='date']")
            
            if not date_inputs:
                # Try more generic selectors
                date_inputs = self.driver.find_elements(By.XPATH, 
                    "//input[contains(@placeholder, 'date') or contains(@placeholder, 'Date')] | "
                    "//input[contains(@class, 'date') or contains(@id, 'date')]")
            
            for date_input in date_inputs:
                if date_input.is_displayed():
                    self.date_input_count += 1
                    print(f"Found date input (encounter #{self.date_input_count})")
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", date_input)
                    self.human_delay(0.5, 1)
                    
                    # Click to open calendar if needed
                    date_input.click()
                    self.human_delay(1, 2)
                    
                    # Check what type of date input it is by placeholder or label
                    placeholder = date_input.get_attribute("placeholder") or ""
                    label_text = ""
                    try:
                        label = date_input.find_element(By.XPATH, "./../label | ./../../label | ./preceding::label[1]")
                        label_text = label.text.lower()
                    except:
                        pass
                    
                    # Determine date format needed
                    if "year" in placeholder.lower() or "year" in label_text:
                        if "month" in placeholder.lower() or "month" in label_text:
                            if "day" in placeholder.lower() or "date" in placeholder.lower() or "day" in label_text:
                                # Full date: 30 Jan 2026
                                date_str = "30/01/2026"
                                date_str_iso = "2026-01-30"
                                print("Selecting full date: 30 Jan 2026")
                            else:
                                # Month and Year: Jan 2026
                                date_str = "01/2026"
                                date_str_iso = "2026-01"
                                print("Selecting month and year: Jan 2026")
                        else:
                            # Year only: 2026
                            date_str = "2026"
                            date_str_iso = "2026"
                            print("Selecting year only: 2026")
                    else:
                        # Default: full date 30 Jan 2026
                        date_str = "30/01/2026"
                        date_str_iso = "2026-01-30"
                        print("Selecting full date: 30 Jan 2026")
                    
                    # Try different methods to set the date
                    input_type = date_input.get_attribute("type")
                    date_to_use = date_str_iso if input_type == "date" else date_str
                    
                    try:
                        # Method 1: Direct input value
                        date_input.clear()
                        date_input.send_keys(date_to_use)
                        self.human_delay(0.5, 1)
                    except:
                        try:
                            # Method 2: JavaScript - try both formats
                            self.driver.execute_script(f"arguments[0].value = '{date_str_iso}';", date_input)
                            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", date_input)
                            self.human_delay(0.5, 1)
                        except:
                            try:
                                self.driver.execute_script(f"arguments[0].value = '{date_str}';", date_input)
                                self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", date_input)
                                self.human_delay(0.5, 1)
                            except:
                                pass
                    
                    # Try to select date from calendar picker if it opened
                    try:
                        # Navigate to 2026 in calendar picker
                        try:
                            year_selectors = [
                                "//select[contains(@class, 'year')]",
                                "//button[contains(@class, 'year')]",
                                "//span[contains(@class, 'year')]",
                                "//div[contains(@class, 'year')]"
                            ]
                            for selector in year_selectors:
                                try:
                                    year_elem = self.driver.find_element(By.XPATH, selector)
                                    if year_elem.is_displayed():
                                        year_elem.click()
                                        self.human_delay(0.5, 1)
                                        # Select 2026
                                        try:
                                            year_2026 = self.driver.find_element(By.XPATH, f"//option[text()='2026'] | //*[text()='2026']")
                                            year_2026.click()
                                            self.human_delay(0.5, 1)
                                            print("Selected year 2026")
                                        except:
                                            # Try typing 2026
                                            year_elem.send_keys("2026")
                                            self.human_delay(0.5, 1)
                                        break
                                except:
                                    continue
                        except:
                            pass
                        
                        # If month selection is needed (for Jan 2026 or 30 Jan 2026)
                        if "Jan" in date_str or "01" in date_str:
                            try:
                                month_selectors = [
                                    "//select[contains(@class, 'month')]",
                                    "//button[contains(@class, 'month')]",
                                    "//span[contains(@class, 'month')]",
                                    "//div[contains(@class, 'month')]"
                                ]
                                for selector in month_selectors:
                                    try:
                                        month_elem = self.driver.find_element(By.XPATH, selector)
                                        if month_elem.is_displayed():
                                            month_elem.click()
                                            self.human_delay(0.5, 1)
                                            # Select January
                                            try:
                                                jan = self.driver.find_element(By.XPATH, f"//option[contains(text(), 'Jan')] | //*[contains(text(), 'Jan')] | //option[text()='1']")
                                                jan.click()
                                                self.human_delay(0.5, 1)
                                                print("Selected January")
                                            except:
                                                pass
                                            break
                                    except:
                                        continue
                            except:
                                pass
                        
                        # If day selection is needed (for 30 Jan 2026)
                        if "30" in date_str:
                            try:
                                calendar_selectors = [
                                    "//td[@class='day' or contains(@class, 'day')]",
                                    "//div[contains(@class, 'day')]",
                                    "//span[contains(@class, 'day')]",
                                    "//button[contains(@class, 'day')]"
                                ]
                                for selector in calendar_selectors:
                                    try:
                                        days = self.driver.find_elements(By.XPATH, selector)
                                        for day in days:
                                            if day.text.strip() == "30" and day.is_displayed():
                                                day.click()
                                                print("Selected day 30")
                                                self.human_delay(1, 2)
                                                return True
                                    except:
                                        continue
                            except:
                                pass
                    except:
                        pass
                    
                    # If calendar selection didn't work, try pressing Enter or Tab
                    try:
                        from selenium.webdriver.common.keys import Keys
                        date_input.send_keys(Keys.ENTER)
                        self.human_delay(0.5, 1)
                    except:
                        pass
                    
                    return True
            
            return False
        except Exception as e:
            print(f"Error handling date calendar: {str(e)}")
            return False
    
    def complete_application_flow(self):
        """Complete the application flow until 'Applied' appears"""
        max_iterations = 100 # Safety limit
        iteration = 0
        initial_url = self.driver.current_url  # Track initial URL to detect redirects
        
        while iteration < max_iterations:
            iteration += 1
            print(f"Application step {iteration}...")
            
            # Store current URL before any actions
            current_url_before = self.driver.current_url
            
            self.human_delay(2, 3)
            
            # Check if page redirected (URL changed significantly)
            current_url_after = self.driver.current_url
            if current_url_before != current_url_after:
                # Check if it's a significant redirect (not just hash change)
                url_before_clean = current_url_before.split('#')[0].split('?')[0]
                url_after_clean = current_url_after.split('#')[0].split('?')[0]
                if url_before_clean != url_after_clean:
                    print(f"Page redirected from {url_before_clean} to {url_after_clean}")
                    print("Stopping loop due to page redirect")
                    time.sleep(2)
                    return True
            
            # Check if browser is closed
            if self.check_browser_closed():
                return False
            
            # Check for "Your application" or "Applied" text - close browser if found
            try:
                success_elements = self.driver.find_elements(By.XPATH, 
                    "//*[contains(text(), 'Your application')] | "
                    "//*[contains(text(), 'application was successful')] | "
                    "//*[contains(text(), 'Application successful')] | "
                    "//*[contains(text(), 'Applied')]")
                if success_elements:
                    for elem in success_elements:
                        if elem.is_displayed():
                            print("Found 'Applied' or 'Your application' message!")
                            time.sleep(2)
                            # Close browser
                            if self.driver:
                                self.driver.quit()
                                print("Browser closed after finding success message")
                            return True
            except:
                pass
            
            # Check if browser is closed
            if self.check_browser_closed():
                return False
            
            # Check for "previously applied" message
            if self.check_previously_applied_message():
                print("Handled 'previously applied' message, returning to recommended jobs")
                return True
            
            # Check for date calendar input first
            if self.handle_date_calendar():
                print("Handled date calendar input")
                self.human_delay(1, 2)
                
                # Check if browser is closed
                if self.check_browser_closed():
                    return False
                
                # Click Save button after calendar input
                try:
                    save_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "div.sendMsg, .sendMsg"))
                    )
                    save_button.click()
                    print("Clicked Save button after calendar input")
                    self.human_delay(2, 3)
                except:
                    # Try XPath selectors
                    try:
                        save_btn = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'sendMsg')] | //div[contains(text(), 'Save')] | //button[contains(text(), 'Save')]"))
                        )
                        save_btn.click()
                        print("Clicked Save button after calendar input (alternative)")
                        self.human_delay(2, 3)
                    except:
                        print("Could not find Save button after calendar input")
                
                # Check if page redirected after date selection
                if self.driver.current_url != current_url_before:
                    url_before_clean = current_url_before.split('#')[0].split('?')[0]
                    url_after_clean = self.driver.current_url.split('#')[0].split('?')[0]
                    if url_before_clean != url_after_clean:
                        print("Page redirected after date selection, stopping loop")
                        return True
                # Continue to next iteration
                continue
            
            # Try to find text box (contenteditable div with userInput pattern)
            text_box_found = False
            try:
                # Look for contenteditable div with userInput in id
                text_boxes = self.driver.find_elements(By.CSS_SELECTOR, "div[contenteditable='true'][id*='userInput'], div.textArea[contenteditable='true']")
                for text_box in text_boxes:
                    if text_box.is_displayed():
                        print("Found text box...")
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", text_box)
                        self.human_delay(0.5, 1)
                        
                        # Check if text box is prefilled
                        current_text = text_box.text.strip() or text_box.get_attribute("innerText") or ""
                        if current_text and current_text != "":
                            print(f"Text box is prefilled with: '{current_text}'. Clicking Save...")
                            text_box_found = True
                            # Will click Save button below
                            break
                        else:
                            # Not prefilled, enter "4"
                            print("Text box is empty, entering '4'...")
                            text_box.click()
                            self.human_delay(0.3, 0.5)
                            self.driver.execute_script("arguments[0].innerText = '';", text_box)
                            self.driver.execute_script("arguments[0].innerText = '4';", text_box)
                            # Trigger input event
                            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", text_box)
                            text_box_found = True
                            print("Entered '4' in text box")
                            self.human_delay(1, 2)
                            break
            except Exception as e:
                print(f"Error handling text box: {str(e)}")
            
            # If text box was found, click Save
            if text_box_found:
                # Check if browser is closed
                if self.check_browser_closed():
                    return False
                
                try:
                    save_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "div.sendMsg, .sendMsg"))
                    )
                    save_button.click()
                    print("Clicked Save button")
                    self.human_delay(2, 3)
                    
                    # Check if browser is closed
                    if self.check_browser_closed():
                        return False
                    
                    # Check for success message
                    try:
                        success_elements = self.driver.find_elements(By.XPATH, 
                            "//*[contains(text(), 'Your application was successful')] | "
                            "//*[contains(text(), 'application was successful')]")
                        if success_elements:
                            for elem in success_elements:
                                if elem.is_displayed():
                                    print("Found 'Your application was successful' message!")
                                    time.sleep(2)
                                    return True  # Return True, don't close browser
                    except:
                        pass
                    
                    # Check if page redirected after save
                    if self.driver.current_url != current_url_before:
                        url_before_clean = current_url_before.split('#')[0].split('?')[0]
                        url_after_clean = self.driver.current_url.split('#')[0].split('?')[0]
                        if url_before_clean != url_after_clean:
                            print("Page redirected after Save, stopping loop")
                            return True
                    continue
                except:
                    print("Could not find Save button after text box")
            
            # Try to find radio buttons
            radio_found = False
            try:
                # Look for radio button labels (like "15 Days or less")
                radio_labels = self.driver.find_elements(By.CSS_SELECTOR, "label.ssrc__label, label[for*='Days'], input[type='radio'] + label")
                if not radio_labels:
                    # Try alternative selectors
                    radio_labels = self.driver.find_elements(By.XPATH, "//label[contains(@class, 'ssrc__label')] | //label[contains(text(), 'Days')]")
                
                if radio_labels:
                    # Click first radio button
                    first_radio = radio_labels[0]
                    if first_radio.is_displayed():
                        print(f"Found radio button: {first_radio.text}")
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", first_radio)
                        self.human_delay(0.5, 1)
                        
                        # Try clicking the label or associated input
                        try:
                            # Get the 'for' attribute to find associated input
                            for_attr = first_radio.get_attribute("for")
                            if for_attr:
                                radio_input = self.driver.find_element(By.ID, for_attr)
                                self.driver.execute_script("arguments[0].click();", radio_input)
                            else:
                                first_radio.click()
                        except:
                            first_radio.click()
                        
                        radio_found = True
                        print("Clicked first radio button")
                        self.human_delay(1, 2)
            except Exception as e:
                print(f"Error handling radio buttons: {str(e)}")
            
            # If radio button was found, click Save
            if radio_found:
                # Check if browser is closed
                if self.check_browser_closed():
                    return False
                
                try:
                    # Try CSS selector first
                    save_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "div.sendMsg, .sendMsg"))
                    )
                    save_button.click()
                    print("Clicked Save button after radio selection")
                    self.human_delay(2, 3)
                    
                    # Check if browser is closed
                    if self.check_browser_closed():
                        return False
                    
                    # Check for success message
                    try:
                        success_elements = self.driver.find_elements(By.XPATH, 
                            "//*[contains(text(), 'Your application was successful')] | "
                            "//*[contains(text(), 'application was successful')]")
                        if success_elements:
                            for elem in success_elements:
                                if elem.is_displayed():
                                    print("Found 'Your application was successful' message!")
                                    time.sleep(2)
                                    return True  # Return True, don't close browser
                    except:
                        pass
                    
                    # Check if page redirected after save
                    if self.driver.current_url != current_url_before:
                        url_before_clean = current_url_before.split('#')[0].split('?')[0]
                        url_after_clean = self.driver.current_url.split('#')[0].split('?')[0]
                        if url_before_clean != url_after_clean:
                            print("Page redirected after Save, stopping loop")
                            return True
                    continue
                except:
                    # Try XPath selectors
                    try:
                        save_btn = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'sendMsg')] | //div[contains(text(), 'Save')] | //button[contains(text(), 'Save')]"))
                        )
                        save_btn.click()
                        print("Clicked Save button (alternative)")
                        self.human_delay(2, 3)
                        
                        # Check if browser is closed
                        if self.check_browser_closed():
                            return False
                        
                        # Check for success message
                        try:
                            success_elements = self.driver.find_elements(By.XPATH, 
                                "//*[contains(text(), 'Your application was successful')] | "
                                "//*[contains(text(), 'application was successful')]")
                            if success_elements:
                                for elem in success_elements:
                                    if elem.is_displayed():
                                        print("Found 'Your application was successful' message!")
                                        time.sleep(2)
                                        if self.driver:
                                            self.driver.quit()
                                            print("Browser closed after successful application")
                                        return True
                        except:
                            pass
                        
                        # Check if page redirected after save
                        if self.driver.current_url != current_url_before:
                            url_before_clean = current_url_before.split('#')[0].split('?')[0]
                            url_after_clean = self.driver.current_url.split('#')[0].split('?')[0]
                            if url_before_clean != url_after_clean:
                                print("Page redirected after Save, stopping loop")
                                return True
                        continue
                    except:
                        print("Could not find Save button after radio selection")
            
            # Check if browser is closed
            if self.check_browser_closed():
                return False
            
            # Check again for success message
            try:
                success_elements = self.driver.find_elements(By.XPATH, 
                    "//*[contains(text(), 'Your application was successful')] | "
                    "//*[contains(text(), 'application was successful')] | "
                    "//*[contains(text(), 'Application successful')]")
                if success_elements:
                    for elem in success_elements:
                        if elem.is_displayed():
                            print("Found 'Your application was successful' message!")
                            time.sleep(2)
                            if self.driver:
                                self.driver.quit()
                                print("Browser closed after successful application")
                            return True
            except:
                pass
            
            # Check again if "Applied" appeared
            try:
                applied_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Applied')]")
                if applied_elements:
                    for elem in applied_elements:
                        if elem.is_displayed():
                            print("Found 'Applied' status on page!")
                            time.sleep(3)  # Wait 3 seconds as requested
                            return True
            except:
                pass
            
            # If neither text box nor radio button found, wait a bit and check again
            if not text_box_found and not radio_found:
                print("No text box or radio button found, waiting...")
                self.human_delay(2, 3)
        
        print("Reached max iterations or could not complete application flow")
        return False
    
    def run(self):
        """Main execution method - simplified use case"""
        try:
            self.setup_driver()
            
            # Check if browser is closed
            if self.check_browser_closed():
                print("Browser closed unexpectedly. Exiting...")
                return
            
            # Login
            print("Performing login...")
            if not self.login():
                print("Login failed. Exiting...")
                return
            
            # Check if browser is closed
            if self.check_browser_closed():
                print("Browser closed unexpectedly. Exiting...")
                return
            
            # Navigate to recommended jobs (clicks "View all")
            print("Navigating to recommended jobs and clicking 'View all'...")
            if not self.navigate_to_recommended_jobs():
                print("Failed to navigate to recommended jobs. Exiting...")
                return
            
            # Check if browser is closed
            if self.check_browser_closed():
                print("Browser closed unexpectedly. Exiting...")
                return
            
            self.human_delay(2, 3)
            
            # Select 5 checkboxes
            print("Selecting 5 checkboxes...")
            selected_checkboxes = self.find_and_select_checkboxes(5)
            
            if not selected_checkboxes:
                print("Could not find 5 checkboxes. Exiting...")
                if self.driver:
                    self.driver.quit()
                return
            
            print(f"Selected {len(selected_checkboxes)} checkboxes")
            
            # Click Apply button
            print("Clicking Apply button...")
            if not self.click_apply_button():
                print("Could not find Apply button. Exiting...")
                if self.driver:
                    self.driver.quit()
                return
            
            # Complete application flow (handles inputs, saves, etc. until "Applied" found)
            print("Completing application flow...")
            self.complete_application_flow()
            
            # Browser will be closed automatically when "Applied" or "Your application" is found
            print("Application process completed")
            
        except Exception as e:
            print(f"Error in automation: {str(e)}")
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                    print("Browser closed")
                except:
                    pass

if __name__ == "__main__":
    automation = NaukriAutomation()
    automation.run()

