import json
import logging
import asyncio
import requests
import bitly_api
from tinydb import TinyDB, Query
from scrapy.selector import Selector
from currency_converter import CurrencyConverter

####     VARIABLES    ####
DEBUG = None
affiliateLinkID = None
bitlyToken = None
c = CurrencyConverter()
##########################

def settingsLoader():
    global DEBUG, affiliateLinkID, bitlyToken
    with open('Modules/settings/config.json', 'r') as f:
        configData = json.load(f)
        if configData['gearbestHound'][0]['DEBUG'] == "True":
            DEBUG = True
        else:
            DEBUG = False
        affiliateLinkID = configData['gearbestHound'][0]['affiliateLinkID']
        bitlyToken = configData['gearbestHound'][0]['bitlyToken']

def short(url, bitlyToken):
    b = bitly_api.Connection(access_token=bitlyToken)
    while True:
        try:
            cookedLink = b.shorten(url)['url']
            break
        except Exception:
            return(url)
    return(cookedLink)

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
        ####### varsInit #######

        ####### tinyDbInit #######
        db = TinyDB('Modules/dbs/offersDB.json', encoding="utf-8")
        offersDB = Query()
        ####### tinyDbInit #######

        ####### SPIDER #######
        spider = Selector(hound.sourceScraper(url))
        links = spider.xpath('//a[@class="gbGoodsItem_title  gbGoodsItem_titlex  "]/@href').getall()
        if not links:
            links = spider.xpath('//a[@class="js-titleLink goodsItem_titleLink"]/@href').getall()
            if not links:
                links = spider.xpath('//a[@class="gbGoodsItem_title   "]/@href').getall()

        for link in links:
            await asyncio.sleep(0.00001)
            link = link.strip()
            spider = Selector(hound.sourceScraper(link))
            oldPrice = spider.xpath('//div[@id="js-panelIntroNormalPrice"]/del[@class="goodsIntro_shopPrice js-currency"]/text()').get()

            if oldPrice is not None:
                oldPrice = oldPrice.strip()
                price = spider.xpath('//div[@id="js-panelIntroNormalPrice"]/span/text()').get()

                oldPrice = float(oldPrice.replace("$",""))
                price = float(price.replace("$",""))
                oldPrice = c.convert(oldPrice, 'USD', 'EUR')
                price = c.convert(price, 'USD', 'EUR')

                oldPrice = round(oldPrice,2)
                price = round(price,2)

                discount = (oldPrice - price)
                title = spider.xpath('//h1[@class="goodsIntro_title"]/text()').get().strip()

                try:
                    dbCompare = db.search(offersDB.offerTitle == title)[0]['offerTitle']
                    offerFlag = False
                except IndexError:
                    offerFlag = True

                if (discount >= acceptedDiscount and offerFlag == True):
                    debugUtils.log("info",f"Offer [{counter}] accepted!")
                    #### Var manipulation Block ####
                    affiliateLink = (f"{link}?lkid={affiliateLinkID}")
                    affiliateLink = short(affiliateLink, bitlyToken)
                    image = spider.xpath('//div[@class="goodsIntro_largeImgWrap"]/img/@data-img').get()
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
