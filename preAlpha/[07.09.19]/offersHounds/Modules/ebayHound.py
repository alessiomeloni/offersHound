import json
import logging
import asyncio
import requests
import bitly_api
from tinydb import TinyDB, Query

####     VARIABLES    ####
DEBUG = None
bitlyToken = None
##########################

def settingsLoader():
    global DEBUG, bitlyToken
    with open('Modules/settings/config.json', 'r') as f:
        configData = json.load(f)
        if configData['ebayHound'][0]['DEBUG'] == "True":
            DEBUG = True
        else:
            DEBUG = False
        bitlyToken = configData['ebayHound'][0]['bitlyToken']

def short(url):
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
                source = requests.get(url, headers=headers).text
                return(source)
            except Exception:
                debugUtils.log("error",f"Error while getting source from [{url}]")

    async def engine(url, acceptedDiscount):
        ####### varsInit #######
        itemIndex = 0
        ####### varsInit #######

        ####### tinyDbInit #######
        db = TinyDB('Modules/dbs/offersDB.json', encoding="utf-8")
        offersDB = Query()
        ####### tinyDbInit #######

        jsonData = json.loads(hound.sourceScraper(url), encoding="utf-8")
        pageSize = jsonData['summary']['pageSize']
        for itemIndex in range(itemIndex, pageSize):
            await asyncio.sleep(0.00001)

            try:
                title = jsonData['items'][itemIndex]['title']
                image = jsonData['items'][itemIndex]['imageUrl']
                price = round(jsonData['items'][itemIndex]['price'], 2)
                oldPrice = jsonData['items'][itemIndex]['originPrice'].replace("EUR","").strip().replace(",",".")
                debugUtils.log("warning",f"{title}")
            except Exception:
                return(None)

            if oldPrice != "":
                try:
                    oldPrice = float(oldPrice)
                except ValueError:
                    oldPrice = oldPrice.split(".")
                    oldPrice = oldPrice[0]+oldPrice[1]
                    oldPrice = float(oldPrice)
                discount = round(oldPrice - price, 2)
                if discount >= acceptedDiscount:
                    try:
                        dbCompare = db.search(offersDB.offerTitle == title)[0]['offerTitle']
                        debugUtils.log("info",f"Offer [{itemIndex}] rejected!")
                    except IndexError:
                        debugUtils.log("info",f"Offer [{itemIndex}] accepted!")
                        affiliateLink = short(jsonData['items'][itemIndex]['itemUrl'])
                        db.insert({'offerTitle': title, 'imageLink': image, 'productLink': affiliateLink,
                                    'price': price, 'oldPrice': oldPrice, 'discount': discount})
                        db.close()
                        return offer(title, image, affiliateLink, price, oldPrice, discount)

if __name__ == "__main__":
    debugUtils.log("warning","I'm a Module")
else:
    settingsLoader()
