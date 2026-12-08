import csv
import requests
from bs4 import BeautifulSoup, Tag, element
from urllib.robotparser import RobotFileParser
import time
import re
from requests import Response


URL: str = "http://localhost:8000"
User_agent: str = "PythonScraper"

# Function to find all links on current page, and return filtered links based on robots.txt rules
def get_links(scraper: BeautifulSoup) -> list[str]:

    # Get all available links on the requested site
    links = scraper.find_all('a')
    links = [link.get('href') for link in links]

    # Iterate through each link in the list and filter out the links that are disallowed
    return list(
        filter(
            lambda x: parser.can_fetch(User_agent, f"/{x.split("/")[0]}/"),
            links
        )
    )


def calculate_storage_size(storage) -> int:
    return int(storage.replace("GB", "")) if "GB" in storage else int(storage.replace("TB", "")) * 1024


def get_current_price(element: element.Tag | None) -> element.Tag | None:
    child = element.find("s", class_="was")
    if child:
        child.decompose() # Remove the child element containing the old price
    return element


def extract(soup: BeautifulSoup, data: list[dict]) -> list[dict]:
    articles = soup.find_all('article', class_='listing')

    for article in articles:
        if "sponsored" in article.get('class'):
            continue

        listing_id = article.get("data-id")
        title = article.find("h2", class_="title").text
        brand, model = title.split(" ", 1)
        storage_gb_text = article.find("li", class_="storage").text
        storage_gb = calculate_storage_size(storage_gb_text)
        condition = article.find("li", class_="condition").text
        city = article.find("li", class_="city").text
        price_text: Tag | None = article.find("p", class_="price")
        price_text = get_current_price(price_text).text.replace(".00", "")
        price = re.sub(r"[^\d]", "", price_text)
        status = "Available" if not article.find("span", class_="sold") else "Sold"

        data.append({
            "listing_id": listing_id,
            "title": title,
            "brand": brand,
            "model": model,
            "storage_gb": storage_gb,
            "condition": condition,
            "city": city,
            "price": int(price) if price else None,
            "status": status
        })
    return data


def save_to_csv(data, fieldnames: list[str]) -> None:
    with open("phones.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def main() -> None:
    while len(links) > 0: # Do we have links we are allowed to scrape??
        for link in links:
            time.sleep(delay_) # Respect the crawl delay time
            path, link = link.split('/')
            if link not in visited_links: # Do not want to revisit previously scraped page
                try:
                    resp: Response = requests.get(f"{URL}/{path}/{link}", headers={"User-Agent": User_agent}, timeout=5)
                    resp.raise_for_status()
                    soup = BeautifulSoup(resp.text, 'html.parser')

                    extract(soup, total_data)
                    save_to_csv(total_data, fields)

                    # Link has been visited, add to visited and remove from links
                    links.remove(f"{path}/{link}")
                    visited_links.add(link)
                    next_links = soup.find_all('a')
                    next_links = [next_link.get('href') for next_link in next_links if next_links]

                    # Add new link to the links list to continue searching until there are no more links to search
                    # We can assume that the "next_links" list will always only have 1 item
                    if next_links and next_links[0] not in visited_links:
                        links.append("".join(f"{path}/{next_links.pop()}"))

                except requests.exceptions.ReadTimeout as err:
                    print("Cannot read file: {}".format(err))


def print_details() -> None:
    no_of_listings: int = len(total_data)
    sold = list(filter(lambda x: x["status"] == "Sold", total_data))
    available = list(filter(lambda x: x["status"] == "Available", total_data))
    average = [int(x["price"]) for x in available if x["price"]]
    cheapest = sorted([x for x in available if x["price"] and x["brand"] == "Samsung"], key=lambda x: x["price"], reverse=False)[0]

    print("Number of listings:", no_of_listings)
    print(f"Sold: {len(sold)}, Available: {len(available)}")
    print(f"Average price of available listings: {round(sum(average) / len(average), 2)}")
    print(f"Cheapest available Samsung: {cheapest["title"]}")


response: Response = requests.get(f"{URL}/", headers={"User-Agent": User_agent}, timeout=5)
response.raise_for_status()
soup: BeautifulSoup = BeautifulSoup(response.text, 'html.parser')

parser: RobotFileParser = RobotFileParser()
parser.set_url(URL + "/robots.txt")
parser.read()
delay_: int = int(parser.crawl_delay(User_agent))

visited_links: set[str] = set()

links = get_links(soup) # Return links filtered for only links we can scrape
total_data: list = []

fields = [
    "listing_id", "title", "brand",
    "model", "storage_gb", "condition",
    "city", "price", "status",
]

main()
print_details()
