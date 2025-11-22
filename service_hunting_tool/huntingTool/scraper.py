import requests
from bs4 import BeautifulSoup
from .models import ScrapData
import random
import time


def data_scrap(search_keyword, seller_type, seller_country, max_results=500):
    base_url = f"https://www.fiverr.com/search/gigs"
    headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Referer': 'https://www.fiverr.com/',  
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    }
    time.sleep(random.uniform(2, 5)) 

    services = []  
    seen_titles = set()

    page = 1
    scraped_count = 0  
    while len(services) < max_results:
        url = f"{base_url}?query={search_keyword}&seller_type={seller_type}&seller_country={seller_country}&page={page}"
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            items = soup.find_all('div', class_='basic-gig-card')
            if not items:
                break 

            for item in items:
                title = item.find('p', class_='f2YMuU6').get_text(strip=True) if item.find('p', class_='f2YMuU6') else "No title available"
                
                
                if title in seen_titles:
                    continue
                seen_titles.add(title)

                description = item.find('p', class_='f2YMuU6').get_text(strip=True) if item.find('p', class_='f2YMuU6') else "No description available"
                price = item.find('span', class_='text-bold').get_text(strip=True) if item.find('span', class_='text-bold') else "No price available"
                sales = item.find('span', class_='rating-count-number').get_text(strip=True) if item.find('span', class_='rating-count-number') else "N/A"
                rating = item.find('strong', class_='rating-score').get_text(strip=True) if item.find('strong', class_='rating-score') else "No rating"
                seller = item.find('span', class_='z58z87a').get_text(strip=True) if item.find('span', class_='z58z87a') else "N/A"
                seller_rank = item.find('p', class_='z58z872').get_text(strip=True) if item.find('p', class_='z58z872') else "No rank"

               
                scraped_count += 1
                services.append({
                    'title': title,
                    'description': description,
                    "price": price,
                    'sales': sales,
                    'rating': rating,
                    'seller': seller,
                    'seller_rank': seller_rank,
                    'scraped_number': scraped_count, 
                })

                
                if len(services) >= max_results:
                    break

            page += 1

        except requests.exceptions.RequestException as e:
            print(f"Error while scraping Fiverr: {e}")
            break

    return services


gigs = data_scrap("web development", "top_rated_seller", "United States")
for gig in gigs:
 print(gig)