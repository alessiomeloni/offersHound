import json
import logging
import asyncio
import requests
from tinydb import TinyDB, Query
from scrapy.selector import Selector
from Modules.packUtils import amazonLink

####     VARIABLES    ####
DEBUG = None
affiliateTag = None
bitlyToken = None
amazonLink = amazonLink.amazonLink
##########################

def settingsLoader():
    global DEBUG, affiliateTag, bitlyToken
    with open('Modules/settings/config.json', 'r') as f:
        configData = json.load(f)
        if configData['amazonHound'][0]['DEBUG'] == "True":
            DEBUG = True
        else:
            DEBUG = False
        affiliateTag = configData['amazonHound'][0]['affiliateTag']
        bitlyToken = configData['amazonHound'][0]['bitlyToken']

class offer:
    def __init__(self, title, image, affiliateLink, price, oldPrice, discount):
        offer.title = title
        offer.image = image
        offer.affiliateLink = affiliateLink
        offer.price = price
        offer.oldPrice = oldPrice
        offer.discount = discount

class debugUtils:
    FORMAT = ('[%(asctime)s] - %(levelname)s : %(message)s')

    def log(level, text):
        if DEBUG is True:
            logging.basicConfig(format=debugUtils.FORMAT, level=logging.INFO)
        else:
            logging.basicConfig(format=debugUtils.FORMAT, level=logging.DEBUG)

        if level is "info":
            logging.info(text)
        if level is "warning":
            logging.warning(text)
        if level is "error":
            logging.error(text)
        if level is "critical":
            logging.critical(text)

class hound:
    def sourceScraper(url):
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3770.100 Safari/537.36'}
        while True:
            try:
                debugUtils.log("info",f"Getting source from [{url[:50]}]")
                source = requests.get(url, headers=headers)
                return(source)
            except Exception:
                debugUtils.log("error",f"Error while getting source from [{url}]")

    async def engine(url, acceptedDiscount):
        ####### varsInit #######
        offerFlag = False
        counter = 0
        linksErrorFlag = True
        maxRetry = 5
        ####### varsInit #######

        ####### tinyDbInit #######
        db = TinyDB('Modules/dbs/offersDB.json', encoding="utf-8")
        offersDB = Query()
        ####### tinyDbInit #######

        ####### SPIDER #######
        ####### BETA #######
        retry = 0
        for retry in range(retry, maxRetry):
            while linksErrorFlag is True:
                spider = Selector(hound.sourceScraper(url))
                links = spider.xpath('//a[@class="a-link-normal a-text-normal"]/@href').getall()
                if not links:
                    linksErrorFlag = True
                else:
                    linksErrorFlag = False
        if retry == maxRetry:
            return None
        ####### BETA #######

        for link in links:
            await asyncio.sleep(0.00001)
            if 'https://www.amazon.it' not in link:
                link = ("https://amazon.it"+link).strip()
            spider = Selector(hound.sourceScraper(link))
            oldPrice = spider.xpath('//span[@class="priceBlockStrikePriceString a-text-strike"]/text()').get()
            if oldPrice is not None:
                oldPrice = oldPrice.strip()
                price = spider.xpath('//span[@id="priceblock_dealprice"]/text()').get()
                if price is None:
                    price = spider.xpath('//span[@id="priceblock_ourprice"]/text()').get()
                    if price is None:
                        price = spider.xpath('//span[@id="priceblock_saleprice"]/text()').get()

                title = spider.xpath('//span[@id="productTitle"]/text()').get().strip()

                ################################
                #### Var manipulation Block ####
                price = price.replace(',','.')
                oldPrice = oldPrice.replace(',','.')
                price = price.replace('€','').strip().split('.')
                oldPrice = oldPrice.replace('€','').strip().split('.')
                price = (f"{price[0]}.{price[1]}")
                oldPrice = (f"{oldPrice[0]}.{oldPrice[1]}")
                discount = (float(oldPrice)-float(price))
                #### Var manipulation Block ####
                ################################

                try:
                    dbCompare = db.search(offersDB.offerTitle == title)[0]['offerTitle']
                    print(dbCompare)
                    offerFlag = False
                except IndexError:
                    offerFlag = True

                if (discount >= acceptedDiscount and offerFlag == True):
                    debugUtils.log("info",f"Offer [{counter}] accepted!")

                    #### Var manipulation Block ####
                    affiliateLink = amazonLink(link, affiliateTag, bitlyToken)
                    image = spider.xpath('//img[@id="landingImage"]/@data-old-hires').get()
                    if not image:
                        image = ("https://i.imgur.com/R5o059Z.png")
                    #### Var manipulation Block ####

                    db.insert({'offerTitle': title, 'imageLink': image, 'productLink': affiliateLink,
                                'price': price, 'oldPrice': oldPrice, 'discount': discount})
                    db.close()
                    return offer(title, image, affiliateLink, price, oldPrice, discount)
                else:
                    debugUtils.log("info",f"Offer [{counter}] rejected!")
                counter = counter+1
        ####### SPIDER #######
if __name__ == "__main__":
    debugUtils.log("warning","I'm a Module")
else:
    settingsLoader()
