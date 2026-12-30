import re
import asyncio
import logging
import requests
import bitly_api
from furl import furl
from tinydb import TinyDB, Query
from fake_useragent import UserAgent
from scrapy.selector import Selector

class hunter:
    maxRetries = 2

    title              = None
    image              = None
    price              = None
    coupon             = [None, None]
    oldPrice           = None
    affiliateLink      = None
    discountPercentage = None

    def __init__(self, affiliateTag, bitlyToken, dbName, keyword=None, discountOffset=None, target=None):
        self.keyword        = keyword
        self.discountOffset = discountOffset
        self.affiliateTag   = affiliateTag
        self.bitlyToken     = bitlyToken
        self.target         = target
        self.dbName         = dbName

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
        for retry in range(self.maxRetries+2):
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

        if thirdPartyAverage:
            thirdPartyAverage = re.findall(r'[0-9]+', thirdPartyAverage)

            if len(thirdPartyAverage) == 2:
                thirdPartyAverage = float(f"{thirdPartyAverage[0]}.{thirdPartyAverage[1]}")
            elif len(thirdPartyAverage) == 3:
                thirdPartyAverage = float(f"{thirdPartyAverage[0]}{thirdPartyAverage[1]}.{thirdPartyAverage[2]}")
        else:
            thirdPartyAverage = 0

        if amazonAverage:
            amazonAverage = re.findall(r'[0-9]+', amazonAverage)

            if len(amazonAverage) == 2:
                amazonAverage = float(f"{amazonAverage[0]}.{amazonAverage[1]}")
            elif len(amazonAverage) == 3:
                amazonAverage = float(f"{amazonAverage[0]}{amazonAverage[1]}.{amazonAverage[2]}")
        else:
            amazonAverage = 0

        if self.price < thirdPartyAverage or self.price < amazonAverage:
            return True
        else:
            return False

    def dealCheck(self, db, dealsDB, ASIN):
        dealFlag = False

        springRes = db.get(dealsDB.ASIN == ASIN)
        if springRes:
            if self.discountPercentage and springRes['discountPercentage']:
                if self.discountPercentage > float(springRes['discountPercentage']) and self.discountPercentage >= self.discountOffset and self.fakeCheck(ASIN):
                    dealFlag = True
                else:
                    dealFlag = False

            if self.coupon[0] and springRes['coupon']:
                if self.coupon[0] > float(springRes['coupon']):
                    dealFlag = True
                else:
                    dealFlag = False
        elif self.discountPercentage and self.discountPercentage >= self.discountOffset and self.fakeCheck(ASIN):
            dealFlag = True

        return dealFlag

    def makeTheShitReady(self):
        self.title              = None
        self.image              = None
        self.price              = None
        self.coupon             = [None, None]
        self.oldPrice           = None
        self.affiliateLink      = None
        self.discountPercentage = None

    async def engine(self):
        ##########################
        ####### tinyDBinit #######
        db      = TinyDB(f'data/dbs/{self.dbName}.json')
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

            self.makeTheShitReady()
            if not link.startswith('https://www.amazon.it') and not self.target:
                link = ("https://amazon.it"+link).strip()

            for retry in range(self.maxRetries):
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

            for retry in range(self.maxRetries):
                coupon = spider.xpath('//*[@id="vpcButton"]/div/label/span/span/text()').get()
                if coupon: break

            if oldPrice or coupon:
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
                                if not price:
                                    price = spider.xpath('//*[@id="dealprice_savings"]/td[2]/text()').get()
                                    if price: break
                    else:
                        break

                for retry in range(self.maxRetries):
                    title = spider.xpath('/html/head/title/text()').get()
                    title = title.replace('/','').replace('"','').replace('Amazon.it','')
                    if title:
                        title = title.strip()
                        break

                for retry in range(self.maxRetries):
                    ASIN  = spider.xpath('//*[@id="ASIN"]/@value').get()
                    if ASIN:
                        ASIN = ASIN.strip()
                        break

                for retry in range(self.maxRetries):
                    # image = spider.xpath('//img[@id="landingImage"]/@data-old-hires').get()
                    result = spider.xpath('//*[@id="imageBlock_feature_div"]/script[1]/text()').get()
                    images = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', result)
                    for image in images:
                        if "_AC_SL" in image:
                            image = image
                            break
                    if image:
                        break
                    else:
                        image = "https://i.imgur.com/R5o059Z.png"
                        break

                ##############################
                ######### VAR Wizard #########
                if price:
                    price = re.findall(r'[0-9]+', price)
                    if len(price) == 2:
                        self.price = float(f"{price[0]}.{price[1]}")
                    elif len(price) == 3:
                        self.price = float(f"{price[0]}{price[1]}.{price[2]}")

                    if oldPrice:
                        oldPrice = re.findall(r'[0-9]+', oldPrice)
                        if len(oldPrice) == 2:
                            self.oldPrice = float(f"{oldPrice[0]}.{oldPrice[1]}")
                        elif len(oldPrice) == 3:
                            self.oldPrice = float(f"{oldPrice[0]}{oldPrice[1]}.{oldPrice[2]}")

                        discountPercentage      = ((self.oldPrice-self.price)/self.oldPrice)*100
                        self.discountPercentage = round(discountPercentage, 2)

                    if coupon:
                        if '%' in coupon:
                            self.coupon[1] = '%'
                        if '€' in coupon:
                            self.coupon[1] = '€'

                        coupon = re.findall(r'[0-9]+', coupon)
                        if len(coupon) == 1:
                            self.coupon[0] = int(f"{coupon[0]}")
                        elif len(coupon) == 2:
                            self.coupon[0] = float(f"{coupon[0]}.{coupon[1]}")
                        elif len(coupon) == 3:
                            self.coupon[0] = float(f"{coupon[0]}{coupon[1]}.{coupon[2]}")

                    self.title = title
                    self.image = image

                else:
                    break
                ######### VAR Wizard #########
                ##############################

                if not self.target:
                    dealFlag = self.dealCheck(db, dealsDB, ASIN)

                if self.target or dealFlag:
                    logging.info(f"Accepted: Send >>")

                    self.short(furl(link).add({'tag':self.affiliateTag}).url)

                    db.remove(dealsDB.ASIN == ASIN)
                    db.insert({'ASIN': ASIN, 'productLink': self.affiliateLink, 'price': self.price,
                               'oldPrice': self.oldPrice, 'discountPercentage': self.discountPercentage, 'coupon': self.coupon[0]})
                    db.close()

                    return self
                else:
                    logging.info(f"Rejected: Skip >>")
            else:
                logging.warning(f"Rejected: Unable to recognize offer >>")
        return None
