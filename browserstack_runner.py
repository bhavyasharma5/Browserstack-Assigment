"""
BrowserStack Runner
Execute El País scraper on multiple browsers in parallel using BrowserStack Automate.
"""

import os
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.safari.options import Options as SafariOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from threading import Thread
from elpais_scraper import ElPaisScraper
import time

load_dotenv()

BROWSERSTACK_USERNAME = os.getenv('BROWSERSTACK_USERNAME')
BROWSERSTACK_ACCESS_KEY = os.getenv('BROWSERSTACK_ACCESS_KEY')
BS_HUB_URL = f"https://{BROWSERSTACK_USERNAME}:{BROWSERSTACK_ACCESS_KEY}@hub.browserstack.com/wd/hub"


def get_browserstack_driver(browser_config):
    """
    Create a BrowserStack driver with specified configuration
    
    Args:
        browser_config: Dictionary with browser capabilities
    
    Returns:
        WebDriver instance
    """
    bstack_options = {
        "userName": BROWSERSTACK_USERNAME,
        "accessKey": BROWSERSTACK_ACCESS_KEY,
        "projectName": "El Pais Scraper",
        "buildName": "Opinion Section Scraper",
        "sessionName": browser_config['sessionName'],
        "debug": "true",
        "networkLogs": "true",
        "consoleLogs": "info",
    }
    
    bstack_options.update(browser_config.get('bstack_options', {}))
    
    browser_name = browser_config['browserName'].lower()
    
    if browser_name == 'chrome':
        options = ChromeOptions()
    elif browser_name == 'firefox':
        options = FirefoxOptions()
    elif browser_name == 'safari':
        options = SafariOptions()
    elif browser_name in ['edge', 'microsoftedge']:
        options = EdgeOptions()
    else:
        options = ChromeOptions()
    
    options.set_capability('browserName', browser_config['browserName'])
    options.set_capability('browserVersion', browser_config.get('browserVersion', 'latest'))
    
    if 'os' in browser_config:
        options.set_capability('bstack:options', bstack_options)
        options.set_capability('platformName', browser_config['os'])
        if 'osVersion' in browser_config:
            options.set_capability('os_version', browser_config['osVersion'])
    
    if 'deviceName' in browser_config:
        bstack_options['deviceName'] = browser_config['deviceName']
        bstack_options['realMobile'] = 'true'
        options.set_capability('bstack:options', bstack_options)
    
    driver = webdriver.Remote(
        command_executor=BS_HUB_URL,
        options=options
    )
    
    driver.set_page_load_timeout(60)
    driver.implicitly_wait(10)
    
    return driver


def run_scraper_on_browser(browser_config, thread_id):
    """
    Run the scraper on a specific browser configuration
    
    Args:
        browser_config: Browser configuration dictionary
        thread_id: Thread identifier for logging
    """
    driver = None
    session_name = browser_config['sessionName']
    
    try:
        print(f"\n[Thread {thread_id}] 🚀 Starting: {session_name}")
        
        driver = get_browserstack_driver(browser_config)
        print(f"[Thread {thread_id}] ✓ Driver created for {session_name}")
        
        scraper = ElPaisScraper(driver=driver)
        
        scraper.navigate_to_opinion_section()
        scraper.scrape_articles(num_articles=5)
        scraper.download_images()
        scraper.translate_titles()
        scraper.analyze_repeated_words()
        
        print(f"[Thread {thread_id}] ✅ Completed: {session_name}")
        
        driver.execute_script(
            'browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"passed", "reason": "Test completed successfully"}}'
        )
        
    except Exception as e:
        print(f"[Thread {thread_id}] ❌ Error on {session_name}: {str(e)}")
        
        if driver:
            try:
                driver.execute_script(
                    f'browserstack_executor: {{"action": "setSessionStatus", "arguments": {{"status":"failed", "reason": "{str(e)}"}}}}'
                )
            except:
                pass
    
    finally:
        if driver:
            try:
                driver.quit()
                print(f"[Thread {thread_id}] 🔚 Closed: {session_name}")
            except Exception:
                print(f"[Thread {thread_id}] ℹ Session cleanup: {session_name}")


def main():
    """Main function to run parallel tests on BrowserStack"""
    
    print("=" * 80)
    print("🌐 BROWSERSTACK PARALLEL EXECUTION")
    print("=" * 80)
    
    if not BROWSERSTACK_USERNAME or not BROWSERSTACK_ACCESS_KEY:
        print("\n❌ ERROR: BrowserStack credentials not found!")
        print("Please create a .env file with:")
        print("  BROWSERSTACK_USERNAME=your_username")
        print("  BROWSERSTACK_ACCESS_KEY=your_access_key")
        print("\nGet your credentials from: https://www.browserstack.com/accounts/settings")
        return
    
    print(f"\n✓ BrowserStack Username: {BROWSERSTACK_USERNAME}")
    print(f"✓ Hub URL configured")
    
    browser_configs = [
        {
            'sessionName': 'Chrome Windows 11',
            'browserName': 'Chrome',
            'browserVersion': 'latest',
            'os': 'Windows',
            'osVersion': '11',
            'bstack_options': {
                'os': 'Windows',
                'osVersion': '11'
            }
        },
        {
            'sessionName': 'Firefox macOS Ventura',
            'browserName': 'Firefox',
            'browserVersion': 'latest',
            'os': 'OS X',
            'osVersion': 'Ventura',
            'bstack_options': {
                'os': 'OS X',
                'osVersion': 'Ventura'
            }
        },
        {
            'sessionName': 'Safari macOS Ventura',
            'browserName': 'Safari',
            'browserVersion': 'latest',
            'os': 'OS X',
            'osVersion': 'Ventura',
            'bstack_options': {
                'os': 'OS X',
                'osVersion': 'Ventura'
            }
        },
        {
            'sessionName': 'Edge Windows 11',
            'browserName': 'MicrosoftEdge',
            'browserVersion': 'latest',
            'os': 'Windows',
            'osVersion': '11',
            'bstack_options': {
                'os': 'Windows',
                'osVersion': '11'
            }
        },
        {
            'sessionName': 'Chrome Samsung Galaxy S23',
            'browserName': 'chrome',
            'deviceName': 'Samsung Galaxy S23',
            'os': 'android',
            'bstack_options': {
                'osVersion': '13.0',
                'deviceName': 'Samsung Galaxy S23',
                'realMobile': 'true'
            }
        }
    ]
    
    print(f"\n📱 Configured {len(browser_configs)} browser combinations:")
    for i, config in enumerate(browser_configs, 1):
        print(f"  {i}. {config['sessionName']}")
    
    print("\n🚀 Starting parallel execution...")
    print("⏱️  This may take 5-10 minutes...\n")
    
    start_time = time.time()
    
    threads = []
    for i, config in enumerate(browser_configs, 1):
        thread = Thread(target=run_scraper_on_browser, args=(config, i))
        thread.start()
        threads.append(thread)
        time.sleep(2)
    
    for thread in threads:
        thread.join()
    
    end_time = time.time()
    duration = end_time - start_time
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 80)
    print(f"⏱️  Total execution time: {duration:.2f} seconds ({duration/60:.2f} minutes)")
    print(f"\n📊 View results on BrowserStack Dashboard:")
    print(f"   https://automate.browserstack.com/dashboard")
    print(f"\n💡 To share your build:")
    print(f"   1. Go to the dashboard")
    print(f"   2. Find your build: 'Opinion Section Scraper'")
    print(f"   3. Click 'Share' button")
    print(f"   4. Make it public and copy the link")
    print("=" * 80)


if __name__ == "__main__":
    main()
