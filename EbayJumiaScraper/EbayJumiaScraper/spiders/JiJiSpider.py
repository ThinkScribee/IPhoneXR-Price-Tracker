import scrapy
import json
from urllib.parse import quote_plus


class JijispiderSpider(scrapy.Spider):
    name = "JiJiSpider"
    allowed_domains = ["jiji.ng"]

    def __init__(self, query="iphone xr", max_pages=55, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.query = query
        self.max_pages = int(max_pages)
        self.current_page = 1

    def start_requests(self):
        encoded_query = quote_plus(self.query)
        url = f"https://jiji.ng/api_web/v1/listing?query={encoded_query}&init_page=true&page=1&webp=false"

        yield scrapy.Request(
            url=url,
            callback=self.parse,
            headers={
                'Accept': 'application/json',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )

    def parse(self, response):
        data = json.loads(response.text)

        adverts = data.get('adverts_list', {}).get('adverts', [])
        self.logger.info(
            f"Page {self.current_page}: Found {len(adverts)} products")

        for advert in adverts:
            product_data = {
                "title": advert.get('title'),
                "price": advert.get('price_title'),
                "link": f"https://jiji.ng{advert.get('url')}" if advert.get('url') else None,
                "region": advert.get('region'),
            }
            yield product_data

        # Check for next page using simple pagination
        total_pages = data.get('adverts_list', {}).get('total_pages', 0)

        self.logger.info(
            f"Total pages: {total_pages}, Current: {self.current_page}, Max: {self.max_pages}")

        # Continue if we haven't reached max pages and there are more pages available
        if self.current_page < self.max_pages and self.current_page < total_pages:
            self.current_page += 1
            encoded_query = quote_plus(self.query)
            next_url = f"https://jiji.ng/api_web/v1/listing?query={encoded_query}&page={self.current_page}&webp=false"

            self.logger.info(f"Following page {self.current_page}")
            yield scrapy.Request(
                url=next_url,
                callback=self.parse,
                headers={
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            )
        else:
            self.logger.info(
                f"Finished scraping. Total pages scraped: {self.current_page}")
