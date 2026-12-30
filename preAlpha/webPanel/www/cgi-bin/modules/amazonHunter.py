import requests
from scrapy.selector import Selector

class offer():
    """
    Data Structure for offers
    """

    def __init__(self, title, image, affiliateLink, price, oldPrice, discount):
        self.title = title
        self.image = image
        self.affiliateLink = affiliateLink
        self.price = price
        self.oldPrice = oldPrice
        self.discount = discount

def sourceScraper(URL):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3770.100 Safari/537.36'}
    source = requests.get(URL, headers=headers)
    return(source)

class fakeAmazonApi():
    """
    docstring for fakeAmazonApi.
    """

    def __init__(self, AffiliateTag):
        self.AffiliateTag=AffiliateTag

    def start(self, Keywords, ItemPages, acceptedDiscount):
        ####### varsInit #######
        offerList=[]
        ####### varsInit #######

        ####### SPIDER #######
        i=1
        for i in range(i, ItemPages):
            URL = (f"https://www.amazon.it/s?k={Keywords}&page={i}")

            ####### Ricerca Link per pagina #######
            linksErrorFlag = True
            while linksErrorFlag is True:
                spider = Selector(sourceScraper(URL))
                links = spider.xpath('//a[@class="a-link-normal a-text-normal"]/@href').getall()
                if not links:
                    linksErrorFlag = True
                else:
                    linksErrorFlag = False
            ####### Ricerca Link per pagina #######

            for link in links:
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

                    title = spider.xpath('//span[@id="productTitle"]/text()').get().strip()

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

                    if (discount >= acceptedDiscount):
                        ################################
                        #### Var manipulation Block ####
                        affiliateLink = (link + "&tag=" + self.AffiliateTag)
                        image = spider.xpath('//img[@id="landingImage"]/@data-old-hires').get()
                        if not image:
                            image = ("https://i.imgur.com/R5o059Z.png")
                        #### Var manipulation Block ####
                        ################################
                        offerList.append(offer(title, image, affiliateLink, price, oldPrice, discount))
        return offerList
        ####### SPIDER #######
"""
amazonApi=fakeAmazonApi(AffiliateTag="dealshunters-21")
offerteAmazon = amazonApi.start(Keywords="Xiaomi", ItemPages=3, acceptedDiscount=1)
print(offerteAmazon)
for offerta in offerteAmazon:
    print(f"{offerta.title}\n{offerta.image}\n{offerta.affiliateLink}\n \
        {offerta.price}\n{offerta.oldPrice}\n{offerta.discount}\n")
    print("*"*20)
"""
