import time
import pandas as pd
from tqdm import tqdm

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def scrape_edx(query="data science", pages=2, sleep_time=5):
    """
    edX scraper (search page).
    Extracts:
    - title
    - partner
    - url
    - level (if detectable)
    """

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)

    all_courses = []

    for page in tqdm(range(1, pages + 1), desc="Scraping edX"):
        url = f"https://www.edx.org/search?q={query}&tab=course&page={page}"
        driver.get(url)
        time.sleep(sleep_time)

        cards = driver.find_elements(By.CSS_SELECTOR, "div.discovery-card")

        for card in cards:
            try:
                title = None
                partner = None
                link = None
                level = None

                # Title
                try:
                    title = card.find_element(By.CSS_SELECTOR, "h3").text.strip()
                except:
                    pass

                # Partner (institution)
                try:
                    partner = card.find_element(By.CSS_SELECTOR, "span.partner-name").text.strip()
                except:
                    pass

                # URL
                try:
                    a = card.find_element(By.CSS_SELECTOR, "a")
                    link = a.get_attribute("href")
                except:
                    pass

                # Detect level from text
                txt = card.text.lower()
                if "beginner" in txt:
                    level = "Beginner"
                elif "intermediate" in txt:
                    level = "Intermediate"
                elif "advanced" in txt:
                    level = "Advanced"

                all_courses.append({
                    "platform": "edX",
                    "course_title": title,
                    "instructor": partner,
                    "rating": None,
                    "num_reviews": None,
                    "learners": None,
                    "price": None,
                    "duration": None,
                    "level": level,
                    "last_updated": None,
                    "category": query,
                    "certificate": True,
                    "description": None,
                    "url": link,
                    "skills_extracted": None
                })

            except:
                continue

    driver.quit()
    return pd.DataFrame(all_courses)


if __name__ == "__main__":
    df = scrape_edx("data science", pages=3)
    df.to_csv("data/raw/edx/edx_raw.csv", index=False)
    print(df.head(10))
    print("Saved: data/raw/edx/edx_raw.csv")
