import scrapy
from scrapy_playwright.page import PageMethod
from playwright_stealth import Stealth


class WalmartSpiderSpider(scrapy.Spider):
    name = "walmart_spider"
    allowed_domains = ["walmart.com"]
    start_urls = ["https://walmart.com"]

    def __init__(self, query="Iphone XR", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.query = query

    async def stealth_page(self, page, request):
        stealth = Stealth()
        await stealth.apply_stealth_async(page)

    def start_requests(self):
        url = f"https://www.walmart.com/search?q={self.query}"
        
        yield scrapy.Request(
            url=url,
            meta={
                "playwright": True,
                "playwright_context": "default",
                "playwright_page_init_callback": self.stealth_page,
                "playwright_page_methods": [
                    PageMethod("wait_for_timeout", 60000)  # Wait 60 seconds for manual CAPTCHA solving
                ]
            },
            callback=self.parse)

    def parse(self, response):
        # Try multiple possible selectors for Walmart's changing structure
        products = response.css('[data-item-id]') or response.css('[data-testid*="list-view"]') or response.css('div[data-automation-id="product-title"]')
        
        self.logger.info(f"Found {len(products)} products")
        
        if not products:
            # Save HTML for debugging
            self.logger.warning("No products found. Saving HTML for inspection.")
            with open('walmart_debug.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            return

        for product in products:
            # Try multiple selector patterns
            title = (
                product.css('span[data-automation-id="product-title"]::text').get() or
                product.css('[data-testid="product-title"]::text').get() or
                product.css('span.normal::text').get() or
                product.css('a[link-identifier*="product"]::text').get()
            )
            
            link = (
                product.css('a[link-identifier]::attr(href)').get() or
                product.css('a::attr(href)').get()
            )
            
            price = (
                product.css('[data-automation-id="product-price"] span::text').get() or
                product.css('div[data-automation-id="product-price"]::text').get() or
                product.xpath('.//span[contains(@class, "price")]/text()').get()
            )

            if title:  # Only yield if we found at least a title
                product_data = {
                    "title": title.strip() if title else None,
                    "link": f"https://www.walmart.com{link}" if link and not link.startswith('http') else link,
                    "price": price.strip() if price else None
                }
                yield product_data
        
        next_page = response.css('a[data-testid="NextPage"]::attr(href)').get()
        if next_page:
            self.logger.info(f"Following next page: {next_page}")
            yield response.follow(next_page, callback=self.parse)
        else:
            self.logger.info("No more pages to follow.")
