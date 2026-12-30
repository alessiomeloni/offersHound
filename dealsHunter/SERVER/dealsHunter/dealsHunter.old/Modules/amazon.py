import asyncio
import logging
import requests
import bitly_api
from furl import furl
from tinydb import TinyDB, Query
from fake_useragent import UserAgent
from scrapy.selector import Selector

class hunter:
    title              = None
    image              = None
    price              = None
    oldPrice           = None
    affiliateLink      = None
    discountPercentage = None

    maxRetries = 3

    def __init__(self, affiliateTag, bitlyToken, keyword=None, discountOffset=None, target=None):
        self.keyword        = keyword
        self.discountOffset = discountOffset
        self.affiliateTag   = affiliateTag
        self.bitlyToken     = bitlyToken
        self.target         = target

    def short(self, url):
        b = bitly_api.Connection(access_token=self.bitlyToken)
        while True:
            try:
                self.affiliateLink = b.shorten(url)['url']
                return
            except Exception:
                self.affiliateLink = url
                return

    def sourceLoader(self, url):
        source = "None"
        while True:
            fakeUserAgent = UserAgent().random
            headers = {'User-Agent': fakeUserAgent}
            logging.info(f"Getting source from [{url[:50]}]")
            try:
                source = requests.get(url, headers=headers)
                if "api-services-support@amazon.com" not in source.text: break
            except: pass
        return source

    def fakeCheck(self, asin):
        spider = Selector(self.sourceLoader(f"https://it.camelcamelcamel.com/product/{asin}"))

        thirdPartyAverage = spider.xpath('//*[@id="content"]/div[5]/div/div[3]/table/tbody[4]/tr[2]/td[2]/text()').get()
        amazonAverage     = spider.xpath('//*[@id="content"]/div[5]/div/div[3]/table/tbody[4]/tr[1]/td[2]/text()').get()

        if thirdPartyAverage and amazonAverage:
            thirdPartyAverage = float(thirdPartyAverage.replace('€','').split(',')[0])
            amazonAverage     = float(amazonAverage.replace('€','').split(',')[0])

            if self.price < thirdPartyAverage or self.price < amazonAverage:
                return True
            else:
                return False
        else:
            return False

    async def engine(self):
        ##########################
        ####### tinyDBinit #######
        db = TinyDB('Modules/dbs/amazonHunter.json')
        dealsDB = Query()
        ####### tinyDBinit #######
        ##########################

        links = []

        if self.target and self.target.startswith('https://'):
            cleanUrl = requests.get(self.target).url
            self.target = furl(cleanUrl).remove(['tag']).url
            links.append(self.target)

        if not self.target:
            for retry in range(self.maxRetries):
                spider = Selector(self.sourceLoader(f"https://www.amazon.it/s?k={self.keyword}&page=1"))
                links = spider.xpath('//a[@class="a-link-normal a-text-normal"]/@href').getall()
                if links: break

        for link in links:
            await asyncio.sleep(0.2)
            if not link.startswith('https://www.amazon.it') and not self.target:
                link = ("https://amazon.it"+link).strip()

            for retry in range(self.maxRetries):
                # if not oldPrice:
                #     oldPrice = spider.xpath('//*[@id="priceblock_ourprice"]/text()').get()
                #     if oldPrice: break
                spider = Selector(self.sourceLoader(link))
                oldPrice = spider.xpath('//span[@class="priceBlockStrikePriceString a-text-strike"]/text()').get() # Should be reviewed
                if not oldPrice:
                    oldPrice = spider.xpath('//*[@id="price"]/table[@class="a-lineitem"]/tbody/tr[1]/td[2]/span[@class="priceBlockStrikePriceString a-text-strike"]/text()').get()
                    if oldPrice: break
                    if not oldPrice:
                        oldPrice = spider.xpath('//*[@id="bundle-v2-price-strikethrough-atf"]/text()').get()
                        if oldPrice: break
                else:
                    break

            if oldPrice:
                for retry in range(self.maxRetries):
                    price = spider.xpath('//*[@id="priceblock_dealprice"]/text()').get()
                    if not price:
                        price = spider.xpath('//*[@id="priceblock_saleprice"]/text()').get()
                        if price: break
                        if not price:
                            price = spider.xpath('//*[@id="priceblock_benefitprice"]/text()').get()
                            if price: break
                            if not price:
                                price = spider.xpath('//*[@id="priceblock_ourprice"]/text()').get()
                                if price: break
                    else:
                        break

                for retry in range(self.maxRetries):
                    title = spider.xpath('/html/head/title/text()').get()
                    if title:
                        title = title.strip()
                        break

                for retry in range(self.maxRetries):
                    ASIN  = spider.xpath('//*[@id="ASIN"]/@value').get()
                    if ASIN:
                        ASIN = ASIN.strip()
                        break

                for retry in range(self.maxRetries):
                    image = spider.xpath('//img[@id="landingImage"]/@data-old-hires').get()
                    if not image:
                        image = ("https://i.imgur.com/R5o059Z.png")
                    else: break

                ##############################
                ######### VAR Wizard #########
                if price and oldPrice:
                    if '-' in price:
                        price = price.split('-')
                        price = (price[0]).strip()

                    price         = price.replace('€','').replace('\xa0','').split(',') # (f"{price[0]}.{price[1]}")
                    self.price    = float(price[0])

                    oldPrice      = oldPrice.replace('€','').replace('\xa0','').split(',') # (f"{oldPrice[0]}.{oldPrice[1]}")
                    self.oldPrice = float(oldPrice[0])

                    discountPercentage      = ((self.oldPrice-self.price)/self.oldPrice)*100
                    self.discountPercentage = round(discountPercentage, 3)

                    self.title = title
                    self.image = image
                else:
                    break
                ######### VAR Wizard #########
                ##############################

                #############################
                ######### DB Spring #########
                offerFlag = False

                springRes = db.get(dealsDB.ASIN == ASIN)
                if springRes:
                    if self.discountPercentage > float(springRes['discountPercentage']):
                        offerFlag = True
                    else:
                        offerFlag = False
                else:
                    offerFlag = True
                ######### DB Spring #########
                #############################

                if self.target or offerFlag and self.discountPercentage >= self.discountOffset and self.fakeCheck(ASIN):
                    logging.info(f"Accepted: Send >>")

                    self.short(furl(link).add({'tag':self.affiliateTag}).url)

                    db.remove(dealsDB.ASIN == ASIN)
                    db.insert({'ASIN': ASIN, 'productLink': self.affiliateLink, 'price': self.price,
                               'oldPrice': self.oldPrice, 'discountPercentage': self.discountPercentage})
                    db.close()

                    return self
                else:
                    logging.info(f"Rejected: Skip >>")
            else:
                logging.info(f"Rejected: Unable to recognize offer >>")
        return None
