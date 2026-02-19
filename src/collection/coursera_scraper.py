import time
import pandas as pd
from tqdm import tqdm

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def scrape_coursera(query="data science", pages=2, sleep_time=5):
    """
    Coursera scraper (search page).
    Extracts:
    - title
    - rating
    - reviews
    - partner
    - level
    - url
    """

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)

    all_courses = []

    for page in tqdm(range(1, pages + 1), desc="Scraping Coursera"):
        url = f"https://www.coursera.org/search?query={query}&page={page}"
        driver.get(url)
        time.sleep(sleep_time)

        # Course cards
        cards = driver.find_elements(By.CSS_SELECTOR, "li.cds-9.css-0.cds-11")

        for card in cards:
            try:
                # URL + title
                a = card.find_element(By.CSS_SELECTOR, "a")
                link = a.get_attribute("href")

                title = None
                try:
                    title = card.find_element(By.CSS_SELECTOR, "h3").text.strip()
                except:
                    pass

                # Partner / Provider
                partner = None
                try:
                    partner = card.find_element(By.CSS_SELECTOR, "p.cds-ProductCard-partnerNames").text.strip()
                except:
                    pass

                # Rating
                rating = None
                try:
                    rating_text = card.find_element(By.CSS_SELECTOR, "p.cds-ProductCard-rating").text.strip()
                    # rating_text example: "4.7"
                    rating = float(rating_text)
                except:
                    pass

                # Reviews
                reviews = None
                try:
                    review_text = card.find_element(By.CSS_SELECTOR, "p.cds-ProductCard-ratingCount").text.strip()
                    # review_text example: "(12,345)"
                    review_text = review_text.replace("(", "").replace(")", "").replace(",", "")
                    if review_text.isdigit():
                        reviews = int(review_text)
                except:
                    pass

                # Difficulty / Level
                level = None
                try:
                    meta_text = card.text.lower()
                    if "beginner" in meta_text:
                        level = "Beginner"
                    elif "intermediate" in meta_text:
                        level = "Intermediate"
                    elif "advanced" in meta_text:
                        level = "Advanced"
                except:
                    pass

                all_courses.append({
                    "platform": "Coursera",
                    "course_title": title,
                    "instructor": partner,
                    "rating": rating,
                    "num_reviews": reviews,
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
    df = scrape_coursera("data science", pages=3)
    df.to_csv("data/raw/coursera/coursera_raw.csv", index=False)
    print(df.head(10))
    print("Saved: data/raw/coursera/coursera_raw.csv")
