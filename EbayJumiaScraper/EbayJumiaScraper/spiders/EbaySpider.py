import scrapy
from scrapy_playwright.page import PageMethod
from playwright_stealth import Stealth


class EbaySpider(scrapy.Spider):
    name = "EbaySpider"

    def __init__(self, query="iphone xr", *args, **kwargs):
        super(EbaySpider, self).__init__(*args, **kwargs)
        self.query = query

    async def stealth_page(self, page, request):
        stealth = Stealth()
        await stealth.apply_stealth_async(page)

    def start_requests(self):
        url = f"https://www.ebay.com/sch/i.html?_nkw={self.query}"
        yield scrapy.Request(
            url=url,
            meta={
                "playwright": True,
                "playwright_page_init_callback": self.stealth_page,
                "playwright_page_methods": [
                    PageMethod("wait_for_selector",
                               "li.s-card", timeout=10000),
                    PageMethod(
                        "evaluate", "window.scrollBy(0, document.body.scrollHeight)"),
                ],
            },
            callback=self.parse
        )

    def parse(self, response):
        products = response.css("li.s-card")

        if not products:
            self.logger.warning(
                "No products found! eBay may have changed their HTML structure.")
            # Print first 2000 chars to debug
            self.logger.info(response.text[:2000])

        for product in products:
            title = product.css(".s-card__title .su-styled-text::text").get()
            link = product.css("a.s-card__link::attr(href)").get()

            product_data = {
                "title": title,
                "link": link,
            }

            if link:
                yield scrapy.Request(link, callback=self.parse_price, meta={
                    "playwright": True, "product_data": product_data, "playwright_page_methods": [PageMethod("wait_for_selector", 'div[data-testid="x-price-primary"]', timeout=10000)]})
        # --- Pagination ---
        next_page = response.css(".pagination__next::attr(href)").get()
        if next_page:
            self.logger.info(f"Following next page: {next_page}")
            yield response.follow(
                next_page,
                callback=self.parse,
                meta={
                    "playwright": True,
                    "playwright_page_init_callback": self.stealth_page,
                    "playwright_page_methods": [
                        PageMethod("wait_for_selector",
                                   "li.s-card", timeout=10000),
                        PageMethod(
                            "evaluate", "window.scrollBy(0, document.body.scrollHeight)"),
                    ],
                }
            )

    def parse_price(self, response):
        product_data = response.meta["product_data"]
        price = response.css(
            'div[data-testid="x-price-primary"] .ux-textspans::text').get()
        if not price:
            price = response.css(
                ".x-price-primary .ux-textspans::text").get()
        product_data["price"] = price
        yield product_data
