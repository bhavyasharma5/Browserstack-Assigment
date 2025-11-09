"""
El País Article Scraper
Scrapes articles from El País Opinion section, translates them, and performs text analysis.
"""

import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from deep_translator import GoogleTranslator
from collections import Counter
import re


class ElPaisScraper:
    """Main scraper class for El País articles"""
    
    def __init__(self, driver=None):
        """
        Initialize the scraper
        Args:
            driver: Optional Selenium WebDriver instance
        """
        self.driver = driver
        self.articles = []
        self.translated_titles = []
        
        if not os.path.exists('images'):
            os.makedirs('images')
    
    def setup_local_driver(self):
        """Set up a local Chrome driver for testing"""
        options = webdriver.ChromeOptions()
        options.add_argument('--lang=es')
        options.add_argument('--start-maximized')
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        try:
            print("📥 Downloading ChromeDriver (first time only)...")
            chromedriver_path = ChromeDriverManager().install()
            print(f"✓ ChromeDriver path: {chromedriver_path}")
            
            # Handle macOS path issue
            if chromedriver_path.endswith('/chromedriver-mac-arm64/THIRD_PARTY_NOTICES.chromedriver'):
                chromedriver_path = chromedriver_path.replace('/THIRD_PARTY_NOTICES.chromedriver', '/chromedriver')
            
            service = ChromeService(chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            
            self.driver.set_page_load_timeout(60)
            self.driver.implicitly_wait(10)
            print("✓ Local Chrome driver initialized")
            
        except Exception as e:
            print(f"❌ Error setting up ChromeDriver: {str(e)}")
            print("\n💡 Trying fallback method...")
            self.driver = webdriver.Chrome(options=options)
            self.driver.set_page_load_timeout(60)
            self.driver.implicitly_wait(10)
            print("✓ Local Chrome driver initialized (fallback)")
    
    def navigate_to_opinion_section(self):
        """Navigate to El País Opinion section and handle cookie consent"""
        print("\n📰 Navigating to El País Opinion section...")
        
        self.driver.get("https://elpais.com")
        time.sleep(2)
        
        # Handle cookie consent popup
        try:
            cookie_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button"))
            )
            cookie_button.click()
            print("✓ Accepted cookies")
        except TimeoutException:
            print("ℹ No cookie popup found")
        except Exception as e:
            print(f"ℹ Cookie handling skipped: {str(e)[:50]}")
        
        self.driver.get("https://elpais.com/opinion/")
        time.sleep(2)
        
        print(f"✓ Current URL: {self.driver.current_url}")
        print(f"✓ Page Title: {self.driver.title}")
    
    def scrape_articles(self, num_articles=5):
        """
        Scrape articles from the Opinion section
        Args:
            num_articles: Number of articles to scrape
        """
        print(f"\n📝 Scraping {num_articles} articles...")
        
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "article"))
            )
        except TimeoutException:
            print("❌ Timeout waiting for articles to load")
            return
        
        article_elements = self.driver.find_elements(By.TAG_NAME, "article")
        print(f"✓ Found {len(article_elements)} article elements on page")
        
        for i, article_elem in enumerate(article_elements[:num_articles]):
            try:
                print(f"\n--- Article {i+1} ---")
                
                # Extract title
                title = "No title found"
                try:
                    title_elem = article_elem.find_element(By.CSS_SELECTOR, "h2, h3, h1")
                    title = title_elem.text.strip()
                except NoSuchElementException:
                    print("⚠ Title not found for this article")
                
                # Extract link
                link = "No link found"
                try:
                    link_elem = article_elem.find_element(By.TAG_NAME, "a")
                    link = link_elem.get_attribute("href")
                except NoSuchElementException:
                    print("⚠ Link not found for this article")
                
                # Extract image URL
                image_url = None
                try:
                    img_elem = article_elem.find_element(By.TAG_NAME, "img")
                    image_url = img_elem.get_attribute("src")
                except NoSuchElementException:
                    print("⚠ Image not found for this article")
                
                # Extract content preview
                content = ""
                try:
                    preview = article_elem.find_element(By.CSS_SELECTOR, "p, .article-preview, .summary")
                    content = preview.text.strip()[:500] if preview.text else "No preview available"
                except NoSuchElementException:
                    content = "No preview available"
                
                article_data = {
                    'id': i + 1,
                    'title': title,
                    'link': link,
                    'image_url': image_url,
                    'content': content
                }
                self.articles.append(article_data)
                
                print(f"✓ Title: {title[:80]}...")
                print(f"✓ Link: {link}")
                print(f"✓ Image: {image_url[:80] if image_url else 'None'}...")
                print(f"✓ Content length: {len(content)} characters")
                
            except Exception as e:
                print(f"❌ Error scraping article {i+1}: {str(e)}")
        
        print(f"\n✅ Successfully scraped {len(self.articles)} articles")
    
    def download_images(self):
        """Download cover images for all scraped articles"""
        print("\n🖼️  Downloading images...")
        
        for article in self.articles:
            if article['image_url']:
                try:
                    response = requests.get(article['image_url'], timeout=10)
                    if response.status_code == 200:
                        filename = f"images/article_{article['id']}.jpg"
                        with open(filename, 'wb') as f:
                            f.write(response.content)
                        print(f"✓ Downloaded image for article {article['id']}: {filename}")
                    else:
                        print(f"⚠ Failed to download image for article {article['id']}: Status {response.status_code}")
                except Exception as e:
                    print(f"❌ Error downloading image for article {article['id']}: {str(e)}")
            else:
                print(f"⚠ No image URL for article {article['id']}")
    
    def translate_titles(self):
        """Translate article titles from Spanish to English"""
        print("\n🌐 Translating titles to English...")
        
        translator = GoogleTranslator(source='es', target='en')
        
        for article in self.articles:
            try:
                translated = translator.translate(article['title'])
                self.translated_titles.append(translated)
                article['translated_title'] = translated
                
                print(f"\nArticle {article['id']}:")
                print(f"  Spanish: {article['title']}")
                print(f"  English: {translated}")
                
            except Exception as e:
                print(f"❌ Error translating article {article['id']}: {str(e)}")
                self.translated_titles.append("")
    
    def analyze_repeated_words(self):
        """Find words repeated more than twice in translated titles"""
        print("\n🔍 Analyzing repeated words in translated titles...")
        
        all_text = " ".join(self.translated_titles)
        words = re.findall(r'\b[a-z]+\b', all_text.lower())
        word_counts = Counter(words)
        repeated_words = {word: count for word, count in word_counts.items() if count > 2}
        
        if repeated_words:
            print("\n📊 Words repeated more than twice:")
            for word, count in sorted(repeated_words.items(), key=lambda x: x[1], reverse=True):
                print(f"  '{word}': {count} times")
        else:
            print("\nℹ No words repeated more than twice")
        
        return repeated_words
    
    def print_summary(self):
        """Print a summary of all scraped articles"""
        print("\n" + "="*80)
        print("📋 ARTICLE SUMMARY")
        print("="*80)
        
        for article in self.articles:
            print(f"\n🔹 Article {article['id']}")
            print(f"Title (ES): {article['title']}")
            if 'translated_title' in article:
                print(f"Title (EN): {article['translated_title']}")
            print(f"Link: {article['link']}")
            print(f"Content Preview: {article['content'][:200]}...")
            print("-" * 80)
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            print("\n✓ Browser closed")


def main():
    """Main function to run the scraper"""
    print("="*80)
    print("🚀 EL PAÍS ARTICLE SCRAPER")
    print("="*80)
    
    scraper = ElPaisScraper()
    
    try:
        scraper.setup_local_driver()
        scraper.navigate_to_opinion_section()
        scraper.scrape_articles(num_articles=5)
        scraper.print_summary()
        scraper.download_images()
        scraper.translate_titles()
        scraper.analyze_repeated_words()
        
        print("\n✅ All tasks completed successfully!")
        
    except Exception as e:
        print(f"\n❌ An error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        scraper.close()


if __name__ == "__main__":
    main()
