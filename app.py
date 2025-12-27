"""
Amazon Review Request Bot
Automates review requests through Amazon Seller Central (Updated 2025 UI)
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AmazonReviewRequestBot:
    """
    Bot to automate review requests on Amazon Seller Central
    Compatible with 2025 updated UI
    """
    
    # Updated selectors for 2025 UI (may need adjustment based on actual page)
    SELLER_CENTRAL_URL = "https://sellercentral.amazon.com/"
    ORDERS_URL = "https://sellercentral.amazon.com/orders-v3/orders"
    
    def __init__(self, headless=False):
        """
        Initialize the bot
        
        Args:
            headless (bool): Run browser in headless mode
        """
        self.driver = None
        self.headless = headless
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # User agent to appear more like a real browser
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.maximize_window()
            logger.info("Chrome WebDriver initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize WebDriver: %s", e)
            raise
    
    def login(self, email, password):
        """
        Login to Amazon Seller Central
        
        Args:
            email (str): Seller account email
            password (str): Seller account password
            
        Note: This is a template. You'll need to handle 2FA and captcha separately
        """
        try:
            logger.info("Navigating to Seller Central login page...")
            self.driver.get(self.SELLER_CENTRAL_URL)
            
            # Wait for login page to load
            time.sleep(3)
            
            # Find and click login button (selector may need adjustment)
            try:
                login_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.LINK_TEXT, "Log in"))
                )
                login_button.click()
                logger.info("Clicked login button")
            except TimeoutException:
                logger.warning("Login button not found, may already be on login page")
            
            # Wait for email field
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "ap_email"))
            )
            email_field.send_keys(email)
            logger.info("Entered email")
            
            # Click continue
            continue_button = self.driver.find_element(By.ID, "continue")
            continue_button.click()
            time.sleep(2)
            
            # Enter password
            password_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "ap_password"))
            )
            password_field.send_keys(password)
            logger.info("Entered password")
            
            # Click sign in
            sign_in_button = self.driver.find_element(By.ID, "signInSubmit")
            sign_in_button.click()
            
            # Wait for potential 2FA or redirect
            time.sleep(5)
            
            logger.info("Login process completed (may require 2FA verification)")
            return True
            
        except Exception as e:
            logger.error("Login failed: %s", e)
            return False
    
    def navigate_to_orders(self):
        """Navigate to the Orders page"""
        try:
            logger.info("Navigating to Orders page...")
            self.driver.get(self.ORDERS_URL)
            
            # Wait for orders page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            time.sleep(3)  # Additional wait for dynamic content
            logger.info("Orders page loaded")
            return True
            
        except Exception as e:
            logger.error("Failed to navigate to orders: %s", e)
            return False
    
    def find_eligible_orders(self, days_back=30):  # pylint: disable=unused-argument
        """
        Find orders eligible for review requests
        
        Args:
            days_back (int): Number of days to look back for orders (currently unused)
            
        Returns:
            list: List of order IDs eligible for review requests
        """
        eligible_orders = []
        
        try:
            # Note: Selectors need to be updated based on actual 2025 UI structure
            # This is a template that needs customization
            
            # Wait for orders table to load
            time.sleep(5)
            
            # Find order rows (selector needs to match actual UI)
            # Common patterns: table rows, div containers, etc.
            order_elements = self.driver.find_elements(
                By.CSS_SELECTOR, 
                "tr[data-order-id], .order-row, [data-testid*='order']"
            )
            
            logger.info(f"Found {len(order_elements)} potential order elements")
            
            # Filter eligible orders based on criteria
            for order_element in order_elements:
                try:
                    # Extract order ID and check eligibility
                    # This logic needs to be customized based on actual UI
                    order_id = order_element.get_attribute("data-order-id")
                    
                    if order_id:
                        # Check if review request button exists for this order
                        if self.is_review_request_available(order_element):
                            eligible_orders.append(order_id)
                            logger.info(f"Found eligible order: {order_id}")
                
                except Exception as e:
                    logger.warning("Error processing order element: %s", e)
                    continue
            
            return eligible_orders
            
        except Exception as e:
            logger.error("Error finding eligible orders: %s", e)
            return eligible_orders
    
    def is_review_request_available(self, order_element):
        """
        Check if review request is available for an order
        
        Args:
            order_element: Selenium WebElement for the order row
            
        Returns:
            bool: True if review request is available
        """
        try:
            # Look for review request button or link
            # Selectors need to match actual 2025 UI
            review_buttons = order_element.find_elements(
                By.XPATH,
                ".//button[contains(text(), 'Request Review')] | "
                ".//a[contains(text(), 'Request Review')] | "
                ".//button[@aria-label*='review']"
            )
            
            return len(review_buttons) > 0
            
        except Exception as e:
            logger.warning("Error checking review availability: %s", e)
            return False
    
    def request_review(self, order_id):
        """
        Request a review for a specific order
        
        Args:
            order_id (str): The order ID to request review for
            
        Returns:
            bool: True if review request was successful
        """
        try:
            logger.info(f"Requesting review for order: {order_id}")
            
            # Navigate to order details or find the order in list
            # This needs to be customized based on actual UI flow
            
            # Method 1: Click review button directly from orders list
            # Method 2: Open order details and click review button
            
            # Template for finding and clicking review request button
            review_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    f"//button[contains(@data-order-id, '{order_id}') and contains(text(), 'Request Review')]"
                ))
            )
            
            review_button.click()
            logger.info(f"Clicked review request button for order {order_id}")
            
            # Wait for confirmation or handle any popup
            time.sleep(2)
            
            # Confirm if needed
            try:
                confirm_button = self.driver.find_element(
                    By.XPATH,
                    "//button[contains(text(), 'Confirm') or contains(text(), 'Send')]"
                )
                confirm_button.click()
                logger.info(f"Confirmed review request for order {order_id}")
            except NoSuchElementException:
                logger.info("No confirmation needed")
            
            time.sleep(1)
            return True
            
        except Exception as e:
            logger.error("Failed to request review for order %s: %s", order_id, e)
            return False
    
    def process_review_requests(self, max_requests=10, delay_between_requests=5):
        """
        Process multiple review requests with rate limiting
        
        Args:
            max_requests (int): Maximum number of review requests to process
            delay_between_requests (int): Delay in seconds between requests
        """
        try:
            # Navigate to orders
            if not self.navigate_to_orders():
                return False
            
            # Find eligible orders
            eligible_orders = self.find_eligible_orders()
            
            if not eligible_orders:
                logger.info("No eligible orders found")
                return False
            
            logger.info(f"Found {len(eligible_orders)} eligible orders")
            
            # Process requests with rate limiting
            processed = 0
            for order_id in eligible_orders[:max_requests]:
                if self.request_review(order_id):
                    processed += 1
                    logger.info(f"Successfully processed {processed}/{max_requests} requests")
                
                # Rate limiting
                if processed < max_requests:
                    time.sleep(delay_between_requests)
            
            logger.info(f"Completed processing {processed} review requests")
            return True
            
        except Exception as e:
            logger.error("Error processing review requests: %s", e)
            return False
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")


def main():
    """Main function - Example usage"""
    # Initialize bot for testing
    # bot = AmazonReviewRequestBot(headless=False)
    
    try:
        # Login (you'll need to provide credentials)
        # bot.login("your_email@example.com", "your_password")
        
        # Process review requests
        # bot.process_review_requests(max_requests=10, delay_between_requests=5)
        
        logger.info("Bot setup complete. Uncomment login and process_review_requests to use.")
        
    except Exception as e:
        logger.error("Error in main: %s", e)
    finally:
        # Keep browser open for testing
        # bot.close()
        pass


if __name__ == "__main__":
    main()
