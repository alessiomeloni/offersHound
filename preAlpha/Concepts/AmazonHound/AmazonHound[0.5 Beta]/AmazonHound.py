import time
import emoji
import pickle
import telepot
import requests
import bottlenose
import configparser
from bs4 import BeautifulSoup
from pyshorteners import Shortener
from telepot.loop import MessageLoop

parser = configparser.ConfigParser()
parser.read('settings.ini')

class emoji:
    CheckMark = emoji.emojize(":white_check_mark:", use_aliases=True)
    ArrowRight = emoji.emojize(":arrow_right:", use_aliases=True)
    MoneyBag = emoji.emojize(":moneybag:", use_aliases=True)
    Euro = emoji.emojize(":euro:", use_aliases=True)
    Loading = emoji.emojize(":arrows_counterclockwise:", use_aliases=True)
    Error = emoji.emojize(":o:", use_aliases=True)
    Mag = emoji.emojize(":mag_right:", use_aliases=True)
    Clock = emoji.emojize(":clock7:", use_aliases=True)
    Email = emoji.emojize(":envelope_with_arrow:", use_aliases=True)
    Boom = emoji.emojize(":boom:", use_aliases=True)
    OldPrice = emoji.emojize(":x:", use_aliases=True)
    Graphic = emoji.emojize(":chart_with_downwards_trend:", use_aliases=True)


class settings:
    class user:
        Channel = parser.get('UserSettings', 'Channel')
        SearchIndex = parser.get('UserSettings', 'SearchIndex')
        Start = parser.getint('UserSettings', 'StartHour')
        Stop = parser.getint('UserSettings', 'StopHour')
    class bot:
        Token = parser.get('BotSettings', 'BotToken')
        Bot = telepot.Bot(Token)
        Delay = parser.getint('BotSettings', 'delay')
        AuthorizedId = parser.getint('BotSettings', 'AuthorizedId')
    class amazon:
        AwsAccessKeyId = parser.get('AmazonSettings', 'AwsAccessKeyId')
        AwsSecretAccessKey = parser.get('AmazonSettings', 'AwsSecretAccessKey')
        AwsAssociateTag = parser.get('AmazonSettings', 'AwsAssociateTag')
        Region = parser.get('AmazonSettings', 'Region')
        Amazon = bottlenose.Amazon(AwsAccessKeyId, AwsSecretAccessKey, AwsAssociateTag, Region=Region)
    class bitly:
        BitlyToken = parser.get('BitLy', 'BitlyToken')
        Shortener = Shortener('Bitly', bitly_token=BitlyToken)

#User:
channel = settings.user.Channel
searchIndex = settings.user.SearchIndex
startHour = settings.user.Start
stopHour = settings.user.Stop

#Bot
bot = settings.bot.Bot
delay = settings.bot.Delay

#Amazon
amazon = settings.amazon.Amazon
Keywords = ("c","d","e","f","g","k","n","o","p","q","s","t","u","v","w","x","z")

#BitLy
shortener = settings.bitly.Shortener

class session:
    def reset(chatId):
        sent = bot.sendMessage(chatId, f"{emoji.Loading} `Ripristino della sessione.`", parse_mode='Markdown')
        i = 0
        j = 1
        k = 0
        with open('./data.pkl', 'wb') as f:
            pickle.dump([i, j, k], f)
        time.sleep(0.5)
        edit = telepot.message_identifier(sent)
        bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata ripristinata.`", parse_mode='Markdown')

    def load(chatId):
        while True:
            try:
                sent = bot.sendMessage(chatId, f"{emoji.Loading} `Carico la sessione.`", parse_mode='Markdown')
                with open('data.pkl', 'rb') as f:
                    i, j, k = pickle.load(f)
                time.sleep(0.5)
                edit = telepot.message_identifier(sent)
                bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata caricata.`", parse_mode='Markdown')
                return(i, j, k, edit)
            except Exception as error:
                sent = bot.sendMessage(chatId, f"{emoji.Error} `ERRORE: {error}`", parse_mode='Markdown')
                i = 0
                j = 1
                k = 0
                with open('data.pkl', 'wb') as f:
                    pickle.dump([i, j, k], f)
                time.sleep(1)
                edit = telepot.message_identifier(sent)
                bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata ripristinata.`", parse_mode='Markdown')
                return(i, j, k, edit)

    def save(i,j,k,chatId):
        try:
            sent = bot.sendMessage(chatId, f"{emoji.Loading} `Salvo la sessione.`", parse_mode='Markdown')
            with open('./data.pkl', 'wb') as f:
                pickle.dump([i, j, k], f)
            time.sleep(0.5)
            edit = telepot.message_identifier(sent)
            bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata salvata.`", parse_mode='Markdown')
        except Exception as error:
            bot.sendMessage(chatId, f"{emoji.Error} `ERRORE: {error}`", parse_mode='Markdown')

    def silentSave(i,j,k):
        try:
            with open('./data.pkl', 'wb') as f:
                pickle.dump([i, j, k], f)
        except Exception:
            pass

class offersDatabase:
    def save(offerName):
        with open('OffersDb.txt', 'a') as f:
            f.write(f"{offerName}\n")

    def check(offerName):
        i=0
        with open('OffersDb.txt', 'r') as f:
            offersdb = f.readlines()

            while i < len(offersdb):
                str=offersdb[i]
                l=len(str)
                strComparison=str[0:l-1]
                if strComparison == offerName:
                    flag=False
                    return(flag)
                else:
                    flag=True
                i=i+1

            return(flag)

# #############################################################################################################################

def sourceScraper(url):
    source = requests.get(url).text
    return(source)

def linkShortener(url):
    while True:
        try:
            shortenedLink = shortener.short(url)
            return(shortenedLink)
            break
        except Exception:
            pass

def messageCountdown(chatId):
    k = delay
    sent = bot.sendMessage(chatId, f"{emoji.Clock} `Il prossimo messaggio sarà inviato fra: {k}s`", parse_mode='Markdown')
    while k > 0:
        edit = telepot.message_identifier(sent)
        k = k - 1
        bot.editMessageText(edit, f"{emoji.Clock} `Il prossimo messaggio sarà inviato fra: {k}s`", parse_mode='Markdown')
        time.sleep(1)
    bot.deleteMessage(telepot.message_identifier(sent))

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

def securityCheck(chatId, userid):
    if userid != settings.bot.AuthorizedId:
        if userid == "channel":
            pass
        else:
            bot.sendMessage(chatId,f"{emoji.Error} _Non hai il permesso di usare questo bot._", parse_mode='Markdown')

def cutoffCheck():
    timeNow = int(time.strftime("%H"))
    if timeNow >= startHour and timeNow < stopHour:
        flag = 1
    else:
        flag = 0
    return(flag)

def master(chatId, SearchIndex):
    i, j, k, edit = session.load(chatId)
    while True:
        while i <= 9:
            for i in range(i + 1, 9):
                if cutoffCheck() == 1:
                    while True:
                        try:
                            amazonResponse = amazon.ItemSearch(Keywords="Schede video", SearchIndex=SearchIndex, ItemPage=j)
                            soup = BeautifulSoup(amazonResponse, "html5lib")
                            itemLink = soup.find_all('detailpageurl')[i].get_text()# getting item link
                            pname = soup.find_all('title')[i].get_text()# getting item name
                            break
                        except IndexError:
                            k=k+1

                    soup = BeautifulSoup(sourceScraper(itemLink),"html5lib")

                    try:
                        price = soup.find('span', {"id": "priceblock_saleprice"}).get_text()# getting the item price
                        flag=1
                    except AttributeError:
                        try:
                            price = soup.find('span', {"id": "priceblock_dealprice"}).get_text()
                            flag=1
                        except AttributeError:
                            try:
                                price = soup.find('span', {"id": "priceblock_ourprice"}).get_text()
                                flag=1
                            except AttributeError:
                                flag=0

                    if flag == 1:
                        try:
                            discount = soup.find('td', {"class": "a-span12 a-color-price a-size-base"}).get_text()# getting the item discount
                            discountQuality = stringManipulation(discount)
                            flag=1
                        except (AttributeError, UnboundLocalError):
                            flag=0

                    try:
                        img = soup.find("div", {"class":"imgTagWrapper"}).find("img")
                        img = img["src"]
                    except AttributeError:
                        pass

                    if offersDatabase.check(pname) == True and flag==1 and discountQuality>=10.00:
                        bot.editMessageText(edit, f"*Categoria:* _{SearchIndex}_\n*Ricerca:* _{Keywords[k]}_\n\n{emoji.Mag} `Ho trovato un'offerta per il prodotto {i} nella pagina {j}.`", parse_mode='Markdown')
                        price = price.strip()# deleting space from price
                        discount = discount.strip()# deleting space from discount
                        itemLink = linkShortener(itemLink)# shorting the item link
                        bot.sendMessage(channel, text=f"{emoji.Email} *{pname[0:99]}*\n\n{emoji.MoneyBag} _Prezzo attuale: {price}_\n{emoji.Graphic} *{discount}*\n[{emoji.ArrowRight}]({img}) {itemLink}", parse_mode="Markdown")
                        session.silentSave(i,j,k)
                        offersDatabase.save(pname)
                        messageCountdown(chatId)
                    else:
                        session.silentSave(i,j,k)
                        sent = bot.sendMessage(chatId, f"{emoji.Mag} `Sto cercando l'offerta.`", parse_mode='Markdown')
                        bot.deleteMessage(telepot.message_identifier(sent))
                else:
                    bot.sendMessage(chatId,f"{emoji.Clock} `Arresto il loop delle offerte.`", parse_mode='Markdown')
                    print(time.strftime(f"[%H:%M:%S] - Offers loop stopped"))
                    return

            j = j + 1
            i = 0

            if j == 5:
                j = 1
                i = 0
                k = k + 1

            if k == len(Keywords):
                k = 0

# ####ENGINE#####
def engine(msg):
    contentType, chatType, chatId = telepot.glance(msg)
    if chatType == "channel":
        #########################
        channelName = msg['chat']['title']
        username = msg['chat']['username']
        #########################
        userid = "channel"
        #########################
        messageid = msg['message_id']
        msgcontent = msg['text']
        #########################
        try:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: {msgcontent}"))
        except UnicodeEncodeError:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: I can't encode this message*"))
    else:
        #########################
        userid = msg['from']['id']
        username = msg['from']['username']
        #########################
        messageid = msg['message_id']
        try:
            msgcontent = msg['text']
        except KeyError:
            msgcontent = "Telegram service Message"
        #########################
        try:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: {msgcontent}"))
        except UnicodeEncodeError:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: I can't encode this message*"))

    securityCheck(chatId, userid)

    if msgcontent.startswith("/man"):
        bot.sendMessage(chatId,f"*Manuale di Utilizzo del bot:*\n\n[/start] - _Avvia la ricerca dei prodotti,\n(/start categoria)._\n\n[/reset] - _Ripristina la sessione._\n\n[/resetdb] - _Ripristina il Database delle offerte._", parse_mode='Markdown')

    if msgcontent.startswith("/start") and userid == settings.bot.AuthorizedId:
        msgcontent = msgcontent.split(" ")
        SearchIndex = msgcontent[1]
        master(chatId, SearchIndex)

    if msgcontent == "/reset" and userid == settings.bot.AuthorizedId:
        session.reset(chatId)

# ####ENGINE#####
MessageLoop(bot, engine).run_as_thread()
print(time.strftime("[%x][%X] - Amazon Hound[v.0.4, Beta 4] Online"))
while True:
    pass
