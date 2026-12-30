#!/usr/local/bin/python3.8
# CGI
# import cgi
# import cgitb
# cgitb.enable()
# My Stuff
from modules import amazonHunter

amazonApi=amazonHunter.fakeAmazonApi(AffiliateTag="dealshunters-21")

def offerPrinter(title, image, affiliateLink, price, oldPrice, discount):
    print(f"""
            <div id="deal" class="scale-up-ver-top">
                <p>
                    <img id="dealImage" src="{image}">
                    <h3>{title}</h3>
                    <h4>
                        Prezzo attuale: {price}
                        <br>
                        Prezzo privo di sconto: {oldPrice}
                        <br>
                        Stai risprmiando: {discount}
                    </h4>
                </p>
                <p id="offerDescription">
                    None
                </p>
                <a href="{affiliateLink}" id="Linkbutton" target="_blank">Vedi Offerta</a>
            </div>
              """)

def errorPrinter(error):
    if error == 1:
        print(f"""
                <div id="Error">
                    Oops! Non abbiamo trovato nessuna offerta.
                </div>
              """)
        return
"""
def offerEngine():
    print("Content-type: text/html\n")
    form = cgi.FieldStorage()
    keyword = form.getvalue('keyword')
    keyword = "amazon"

    i=0
    j=1
    for i in range(i, 5):
        print(f"pagina: {j}\n Ciclo n.{i}")
        offerta = amazonApi.start(Keywords=keyword, ItemPage=str(j), acceptedDiscount=1)
        if offerta is None:
            print("Non ho trovato un cazzo")
            j=j+1
        else:
            offerPrinter(offerta.title, offerta.image, offerta.affiliateLink, offerta.price, offerta.oldPrice, offerta.discount)

offerEngine()
"""

def worker():
    # print("Content-type: text/html\n")
    # form = cgi.FieldStorage()
    # keyword = form.getvalue('keyword')

    ####### Vars Init #######
    keyword = "Xiaomi"
    offerteAmazon = None
    ####### Vars Init #######

    import multiprocessing as mp
    pool = mp.Pool(mp.cpu_count())

    offerteAmazon = pool.apply_async(amazonApi.start, args=(keyword, 3, 1))

    while True:
        print("Hei i'm working")
        if offerteAmazon is not None:
            for offerta in offerteAmazon:
                offerPrinter(offerta.title, offerta.image, offerta.affiliateLink, offerta.price, offerta.oldPrice, offerta.discount)
            break


worker()














# OLD VERSION
"""
i=1
for i in range(i, 2):
    data = amazonApi.start(Keywords=keyword, ItemPage=str(i))
    data = dataChef(data)
    if data == False:
        break
    time.sleep(1)


if data != False:
    i=0
    for i in range(i, len(offersList)):
        offerPrinter(offersList[i].LowestNewPrice, offersList[i].LowestUsedPrice, offersList[i].title, offersList[i].image,
                      offersList[i].URL, offersList[i].availability, offersList[i].stock)
else:
    errorPrinter(1)


class offer():

    data structure

    def __init__(self, LowestNewPrice, LowestUsedPrice, title, image, URL, availability,stock):
        self.LowestNewPrice = LowestNewPrice
        self.LowestUsedPrice = LowestUsedPrice
        self.title = title
        self.image = image
        self.URL = URL
        self.availability = availability
        self.stock = stock

offersList=[]

def dataChef(data):

    XML PARSER

    import xmltodict
    data = xmltodict.parse(data)
    root=None
    print(data)
    try:
        if data['ItemSearchResponse']['Items']['Request']['Errors']['Error']['Code'] == "AWS.ECommerceService.NoExactMatches":
            return False
    except KeyError:
        root = data['ItemSearchResponse']['Items']['Item']

    if root:
        itemAmmount = len(root)
        global offersList
        i=0
        for i in range(i, itemAmmount):
            try:
                LowestUsedPrice = root[i]['OfferSummary']['LowestUsedPrice']['FormattedPrice']
                LowestNewPrice = root[i]['OfferSummary']['LowestNewPrice']['FormattedPrice']

                availability = root[i]['Offers']['Offer']['OfferListing']['Availability']
                URL = root[i]['DetailPageURL']
                image = root[i]['LargeImage']['URL']
                title = root[i]['ItemAttributes']['Title'][:45]
                stock = root[i]['OfferSummary']['TotalNew']
                offersList.append(offer(LowestNewPrice, LowestUsedPrice, title, image, URL, availability, stock))
            except KeyError:
                pass
"""
"""
amazonApi=amazon.easyAmazonApi(Endpoint="webservices.amazon.it", AWSAccessKeyId="YOUR_AWS_ACCESS_KEY", SecretAccessKeyId="YOUR_AWS_SECRET",
                    AssociateTag="dealshunters-21", SearchIndex="All", Operation="ItemSearch", ResponseGroup="Images,ItemAttributes,OfferFull")
"""
