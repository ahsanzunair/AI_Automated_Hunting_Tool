import requests
from bs4 import BeautifulSoup
from .models import ScrapData
import random
import time

# Function to introduce a random delay
def random_delay():
    time.sleep(random.uniform(1, 3))  # Random delay between 1 and 3 seconds

# Function to scrape Fiverr data using requests
def data_scrap(search_keyword, seller_type, seller_country):
    # Define the URL with search parameters
    url = f"https://www.fiverr.com/search/gigs?query={search_keyword}&seller_type={seller_type}&seller_country={seller_country}"
    
    try:
        # Use requests to make the GET request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()  # Check if the request was successful (status code 200)

        # Introduce a random delay to avoid rate-limiting
        random_delay()

        # Parse the content with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        services = []  # List to store all gig data

        # Replace 'some_class_name' with the correct class name from Fiverr's DOM
        for item in soup.find_all('div', class_='basic-gig-card'):
            title = item.find('p', class_='f2YMuU6').get_text(strip=True) if item.find('p', class_='f2YMuU6') else "No title available"
            description = item.find('p', class_='f2YMuU6').get_text(strip=True) if item.find('p', class_='f2YMuU6') else "No title available"
            price = item.find('span', class_='text-bold').get_text(strip=True) if item.find('span', class_='text-bold') else "No price available"
            sales = item.find('span', class_='rating-count-number').get_text(strip=True) if item.find('span', class_='rating-count-number') else "N/A"
            rating = item.find('strong', class_='rating-score').get_text(strip=True) if item.find('strong', class_='rating-score') else "No rating"
            seller = item.find('span', class_='z58z87a').get_text(strip=True) if item.find('span', class_='z58z87a') else "N/A"
            seller_rank = item.find('p', class_='z58z872').get_text(strip=True) if item.find('p', class_='z58z872') else "No rank"

            # Create a dictionary for the item and append it to the services list
            services.append({
                'title': title,
                'description': description,
                'price': price,
                'sales': sales,
                'rating': rating,
                'seller': seller,
                'seller_rank': seller_rank,
            })

        return services  # Return the array with all items' data

    except requests.exceptions.RequestException as e:
        print(f"Error while scraping Fiverr: {e}")
        return []

# Example usage
gigs = data_scrap("web development", "top_rated_seller", "United States")
for gig in gigs:
    print(gig)