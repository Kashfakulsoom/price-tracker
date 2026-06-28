import requests
from bs4 import BeautifulSoup
import re

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
}

def get_amazon_price(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.content, "lxml")

        # Try multiple price selectors (Amazon changes them)
        price_selectors = [
            "#priceblock_ourprice",
            "#priceblock_dealprice",
            ".a-price .a-offscreen",
            "#price_inside_buybox",
            ".apexPriceToPay .a-offscreen",
            "#corePriceDisplay_desktop_feature_div .a-offscreen",
        ]

        price_text = None
        for selector in price_selectors:
            element = soup.select_one(selector)
            if element:
                price_text = element.get_text().strip()
                break

        title_element = soup.select_one("#productTitle")
        title = title_element.get_text().strip() if title_element else "Amazon Product"

        if price_text:
            price = float(re.sub(r"[^\d.]", "", price_text.replace(",", "")))
            return {"title": title, "price": price, "site": "Amazon"}

    except Exception as e:
        print(f"Amazon scrape error: {e}")
    return None


def get_flipkart_price(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.content, "lxml")

        price_selectors = [
            "._30jeq3._16Jk6d",
            "._30jeq3",
            "div[class*='_30jeq3']",
            ".CEmiEU ._30jeq3",
        ]

        price_text = None
        for selector in price_selectors:
            element = soup.select_one(selector)
            if element:
                price_text = element.get_text().strip()
                break

        title_selectors = [
            "span.B_NuCI",
            "h1.yhB1nd span",
            "._35KyD6",
        ]
        title = "Flipkart Product"
        for sel in title_selectors:
            el = soup.select_one(sel)
            if el:
                title = el.get_text().strip()
                break

        if price_text:
            price = float(re.sub(r"[^\d.]", "", price_text.replace(",", "")))
            return {"title": title, "price": price, "site": "Flipkart"}

    except Exception as e:
        print(f"Flipkart scrape error: {e}")
    return None


def get_price(url):
    if "amazon" in url.lower():
        return get_amazon_price(url)
    elif "flipkart" in url.lower():
        return get_flipkart_price(url)
    else:
        return None