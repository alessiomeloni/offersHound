import unidecode
import bottlenose
import requests
from bs4 import BeautifulSoup
from pyshorteners import Shortener
from user_agent import generate_user_agent

Amazon = None
searchIndex = None
minDiscount = None
keyword = None
mode = None
shortener = Shortener('Bitly', bitly_token="YOUR_KEY")

class settings():
    def amazon(AwsAccessKeyId, AwsSecretAccessKey, AwsAssociateTag, Region):
        global Amazon
        Amazon = bottlenose.Amazon(AwsAccessKeyId, AwsSecretAccessKey, AwsAssociateTag, Region=Region)
    def search(Keyword, SearchIndex, MinDiscount, Mode):
        global searchIndex
        global minDiscount
        global keyword
        global mode
        searchIndex = SearchIndex
        minDiscount = MinDiscount
        keyword = Keyword
        mode = Mode


class utils:
    def sourceScraper(url):
        headers = {'User-Agent': generate_user_agent(device_type="desktop", os=('mac', 'linux'))}
        source = requests.get(url, timeout=5, headers=headers).text
        return(source)

    def linkShortener(url):
        shortenedLink = shortener.short(url)
        return(shortenedLink)

    def stringManipulation(discount):
        discount = discount.replace("EUR","")
        discount = discount.replace("(","")
        discount = discount.replace("%","")
        discount = discount.replace(")","")
        discount = discount.replace(",",".")
        discount = discount.replace("\n","")
        discount = discount.replace("\t","")
        discount = discount.strip()
        discount = discount.split(" ")
        return float(discount[0])

    class offersDb:
        def save(offerName):
            offerName = unidecode.unidecode(offerName)
            with open("Offers.db", "a") as f:
                f.write(f"{offerName}\n")

        def check(offerName):
            offerName = unidecode.unidecode(offerName)
            flag = False
            with open("Offers.db", "r") as f:
                offersDb = f.readlines()

            for offer in offersDb:
                if offer == offerName+"\n":
                    flag = False
                    return(flag)
                else:
                    flag = True
            return(flag)

def Engine(searchIndex, minDiscount):
    parser = "html5lib"
    product = 0
    page = 1
    while True:
        amazonResponse = Amazon.ItemSearch(Keywords=keyword, SearchIndex=searchIndex, ItemPage=page)
        if page == 6:
            return "None", "None", "None", "None", "None", "None"
        for product in range(product, 10):
            soup = BeautifulSoup(amazonResponse, parser)
            itemLink = soup.find_all('detailpageurl')[product].get_text()# getting item links
            pName = soup.find_all('title')[product].get_text()# getting item names
            asin = soup.find_all('asin')[product].get_text()

            soup = BeautifulSoup(utils.sourceScraper(itemLink), parser)

            try:
                price = soup.find('span', {"id": "priceblock_dealprice"}).get_text()# getting the item price
                flag = True
            except AttributeError:
                try:
                    price = soup.find('span', {"id": "priceblock_ourprice"}).get_text()
                    flag = True
                except AttributeError:
                    try:
                        price = soup.find('span', {"id": "priceblock_saleprice"}).get_text()
                        flag = True
                    except AttributeError:
                        flag = False

            if flag == True:
                try:
                    oldPrice = soup.find('span', {"class": "a-text-strike"}).get_text()
                except AttributeError:
                    flag = False

            if flag == True:
                try:
                    discount = soup.find('td', {"class": "a-span12 a-color-price a-size-base"}).get_text()# getting the item discount
                    discountQuality = utils.stringManipulation(discount)
                    flag = True
                except (AttributeError, UnboundLocalError):
                    flag = False

            if flag == True:
                soup = Amazon.ItemLookup(ItemId=asin, ResponseGroup="Images")
                soup = BeautifulSoup(soup, parser)
                img = soup.find_all("url")[2].get_text()

            if utils.offersDb.check(pName) == True and flag == True and discountQuality>=minDiscount:
                utils.offersDb.save(pName)
                return pName, price, oldPrice, discount, utils.linkShortener(itemLink), utils.linkShortener(img)

        page = page + 1
        product = 0

def start():
    return(Engine(searchIndex, minDiscount))
