import json
import hashlib
import asyncio
import logging
import requests
import bitly_api
from tinydb import TinyDB, Query
from fake_useragent import UserAgent
from scrapy.selector import Selector

class offer:
    """
    Standard data struct for the offers
    """
    def __init__(self, title, image, affiliateLink, price, oldPrice, discount):
        offer.title = title
        offer.image = image
        offer.affiliateLink = affiliateLink
        offer.price = price
        offer.oldPrice = oldPrice
        offer.discount = discount

#################################################
##################### UTILS #####################
def settingsLoader():
    global affiliateTag
    global bitlyToken
    with open('Modules/settings/config.json', 'r') as f:
        configData = json.load(f)
    affiliateTag = configData['amazonHound'][0]['affiliateTag']
    bitlyToken = configData['amazonHound'][0]['bitlyToken']

def short(URL, bitlyToken):
    b = bitly_api.Connection(access_token=bitlyToken)
    while True:
        try:
            cookedLink = b.shorten(URL)['url']
            break
        except Exception:
            return(URL)
    return(cookedLink)

def sourceScraper(URL):
    fakeUserAgent = UserAgent().random
    headers = {'User-Agent': fakeUserAgent}
    logging.info(f"Getting source from [{URL[:50]}]")
    source = requests.get(URL, headers=headers, verify=True)
    return(source)
##################### UTILS #####################
#################################################

async def engine(keyword, acceptedDiscount):
    ##########################
    ####### tinyDbInit #######
    # db = TinyDB('Modules/dbs/offersDB.json', encoding="utf-8")
    db = TinyDB('Modules/dbs/offersDB.json')
    offersDB = Query()
    ####### tinyDbInit #######
    ##########################

    URL = (f"https://www.amazon.it/s?k={keyword}&page=1")

    #########################################
    ####### Ricerca Link nella pagina #######
    # linksErrorFlag = True
    # spider = Selector(sourceScraper(URL))
    # while linksErrorFlag is True:
    #    links = spider.xpath('//a[@class="a-link-normal a-text-normal"]/@href').getall()
    #    if not links:
    #        linksErrorFlag = True
    #        break
    #    else:
    #        linksErrorFlag = False
    ####### Ricerca Link nella pagina #######
    #########################################

    retry = 0
    maxRetry = 5
    for retry in range(retry, maxRetry):
        spider = Selector(sourceScraper(URL))
        links = spider.xpath('//a[@class="a-link-normal a-text-normal"]/@href').getall()

        for link in links:
            await asyncio.sleep(1)
            if 'https://www.amazon.it' not in link:
                link = ("https://amazon.it"+link).strip()

            spider = Selector(sourceScraper(link))

            oldPrice = spider.xpath('//span[@class="priceBlockStrikePriceString a-text-strike"]/text()').get()

            if oldPrice is not None:
                oldPrice = oldPrice.strip()
                price = spider.xpath('//span[@id="priceblock_dealprice"]/text()').get()
                if price is None:
                    price = spider.xpath('//span[@id="priceblock_ourprice"]/text()').get()
                    if price is None:
                        price = spider.xpath('//span[@id="priceblock_saleprice"]/text()').get()

                titleRetry = 0
                for titleRetry in range(titleRetry, maxRetry):
                    try:
                        title = spider.xpath('//span[@id="productTitle"]/text()').get().strip()
                        break
                    except Exception:
                        pass

                    title = None

                ################################
                #### Var manipulation Block ####
                if '-' in price:
                    price = price.split('-')
                    price = (price[0]).strip()
                price = price.replace(',','.')
                oldPrice = oldPrice.replace(',','.')
                price = price.replace('€','').strip().split('.')
                oldPrice = oldPrice.replace('€','').strip().split('.')
                price = (f"{price[0]}.{price[1]}")
                oldPrice = (f"{oldPrice[0]}.{oldPrice[1]}")
                discount = (float(oldPrice)-float(price))
                discount = round(discount, 2)
                #### Var manipulation Block ####
                ################################

                ###################################
                #### Searching in the dataBase ####
                offerFlag = False

                if title or title is not None:
                    tempTitle = title
                else:
                    break

                tempTitle = hashlib.md5(tempTitle.encode()).hexdigest()
                dbResult = db.get(offersDB.offerTitle == tempTitle)
                if (dbResult and float(price) + (10*float(price))/100 < float(dbResult['price'])):
                    offerFlag = True
                elif(dbResult == None):
                    offerFlag = True
                #### Searching in the dataBase ####
                ###################################

                if (discount >= acceptedDiscount and offerFlag == True):
                    logging.info(f"Offer accepted!")

                    ################################
                    #### Var manipulation Block ####
                    affiliateLink = short((link + "&tag=" + affiliateTag), bitlyToken)
                    image = spider.xpath('//img[@id="landingImage"]/@data-old-hires').get()
                    if not image:
                        image = ("https://i.imgur.com/R5o059Z.png")
                    #### Var manipulation Block ####
                    ################################

                    db.insert({'offerTitle': tempTitle, 'productLink': affiliateLink,
                                'price': price, 'oldPrice': oldPrice, 'discount': discount})
                    db.close()

                    return offer(title, image, affiliateLink, price, oldPrice, discount)
                else:
                    logging.info(f"Offer rejected!")

    return None

settingsLoader()
