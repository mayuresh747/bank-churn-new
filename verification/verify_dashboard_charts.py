import time
from playwright.sync_api import sync_playwright

def verify_dashboard_charts():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Go to dashboard
        try:
            page.goto("http://localhost:5173", timeout=60000)
            print("Loaded page")

            # Wait for dashboard to load
            page.wait_for_selector("text=Executive Dashboard", timeout=30000)
            print("Dashboard loaded")

            # Wait for metrics to load
            time.sleep(5)

            # Check for new charts
            page.wait_for_selector("text=Churn Risk by Age Group", timeout=10000)
            print("Found Age Group chart")

            page.wait_for_selector("text=Churn Risk by Products", timeout=10000)
            print("Found Products chart")

            page.wait_for_selector("text=Churn Risk by Credit Score", timeout=10000)
            print("Found Credit Score chart")

            # Take screenshot
            page.screenshot(path="verification/dashboard_charts_screenshot.png", full_page=True)
            print("Screenshot taken")

        except Exception as e:
            print(f"Error: {e}")
            page.screenshot(path="verification/error_charts_screenshot.png")
        finally:
            browser.close()

if __name__ == "__main__":
    verify_dashboard_charts()
