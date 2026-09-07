import os
import time
import random
import logging
import csv
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TwitterScraper:
    def __init__(self, search_term):
        self.search_term = search_term
        self.processed_tweets = set()
        self.output_file = self._generate_filename()
        self._initialize_csv()

    def _generate_filename(self):
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        clean_search = ''.join(c if c.isalnum() else '_' for c in self.search_term)
        clean_search = clean_search[:30]
        return f"tweets_{timestamp}_{clean_search}.csv"

    def _initialize_csv(self):
        headers = ['username', 'handle', 'content', 'likes', 'retweets', 'replies', 'timestamp']
        os.makedirs('data', exist_ok=True)
        self.output_file = os.path.join('data', self.output_file)
        with open(self.output_file, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            logger.info(f"Created new CSV file: {self.output_file}")

    def setup_driver(self):
        try:
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--no-sandbox")
            
            service = Service()
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    })
                """
            })
            
            logger.info("WebDriver set up successfully.")
            return driver
                
        except Exception as e:
            logger.error(f"Error setting up WebDriver: {e}")
            raise

    def _extract_tweet_data(self, tweet):
        try:
            # Extract user information
            user_element = tweet.find_element(By.CSS_SELECTOR, '[data-testid="User-Name"]')
            username = user_element.find_element(By.CSS_SELECTOR, 'span').text
            handle = user_element.find_elements(By.CSS_SELECTOR, 'span')[1].text

            # Extract tweet content
            try:
                content = tweet.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]').text
            except NoSuchElementException:
                content = ""

            # Extract metrics
            metrics = {
                'likes': '0',
                'retweets': '0',
                'replies': '0'
            }
            
            for metric in metrics.keys():
                try:
                    element = tweet.find_element(By.CSS_SELECTOR, f'[data-testid="{metric}"]')
                    metrics[metric] = element.text or '0'
                except NoSuchElementException:
                    pass

            # Extract timestamp
            timestamp = tweet.find_element(By.TAG_NAME, 'time').get_attribute('datetime')

            return {
                'username': username,
                'handle': handle,
                'content': content,
                'likes': metrics['likes'],
                'retweets': metrics['retweets'],
                'replies': metrics['replies'],
                'timestamp': timestamp
            }
        except Exception as e:
            logger.error(f"Error extracting tweet data: {e}")
            return None

    def scrape(self, max_tweets=100):
        driver = self.setup_driver()
        processed_count = 0
        last_processed_count = 0
        no_new_tweets_count = 0
        max_retries = 10

        try:
            search_url = f"https://twitter.com/search?q={self.search_term}&f=live"
            driver.get(search_url)
            time.sleep(5)
                
            while processed_count < max_tweets and no_new_tweets_count < max_retries:
                # First scroll to load new content
                driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
                time.sleep(3)  # Wait for new content to load
                
                # Then scroll back up a bit to trigger Twitter's loading mechanism
                driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight * 0.9);")
                time.sleep(2)  # Short wait
                
                # Then scroll back down
                driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
                time.sleep(3)  # Wait for content to settle

                try:
                    tweets = WebDriverWait(driver, 10).until(
                        EC.presence_of_all_elements_located(
                            (By.CSS_SELECTOR, 'article[data-testid="tweet"]')
                        )
                    )
                    
                    # Process tweets starting from where we left off
                    for tweet in tweets:
                        if processed_count >= max_tweets:
                            break

                        tweet_data = self._extract_tweet_data(tweet)
                        if tweet_data:
                            tweet_id = f"{tweet_data['handle']}_{tweet_data['timestamp']}"
                            
                            if tweet_id not in self.processed_tweets:
                                with open(self.output_file, 'a', newline='', encoding='utf-8-sig') as f:
                                    writer = csv.writer(f)
                                    writer.writerow([
                                        tweet_data['username'],
                                        tweet_data['handle'],
                                        tweet_data['content'],
                                        tweet_data['likes'],
                                        tweet_data['retweets'],
                                        tweet_data['replies'],
                                        tweet_data['timestamp']
                                    ])
                                
                                self.processed_tweets.add(tweet_id)
                                processed_count += 1
                                logger.info(f"Processed tweet {processed_count}/{max_tweets}")

                    # Check if we're still getting new tweets
                    if processed_count == last_processed_count:
                        no_new_tweets_count += 1
                        logger.info(f"No new tweets found, attempt {no_new_tweets_count}/{max_retries}")
                    else:
                        no_new_tweets_count = 0
                        
                    last_processed_count = processed_count

                except TimeoutException:
                    no_new_tweets_count += 1
                    logger.warning(f"Timeout while waiting for tweets, attempt {no_new_tweets_count}/{max_retries}")
                    continue

        except Exception as e:
            logger.error(f"Error during scraping: {e}")
            raise
        finally:
            driver.quit()
            logger.info(f"Scraping completed. Processed {processed_count} tweets.")

def main():
    try:
        print("Make sure Chrome is running with remote debugging enabled.")
        print('Run this command if you haven\'t: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222')
        input("Press Enter once you've logged into Twitter in the Chrome window...")
        
        search_term = input("Enter search term: ")
        max_tweets = int(input("Enter maximum number of tweets to collect: "))

        scraper = TwitterScraper(search_term)
        scraper.scrape(max_tweets)
        
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        raise

if __name__ == "__main__":
    main()
    