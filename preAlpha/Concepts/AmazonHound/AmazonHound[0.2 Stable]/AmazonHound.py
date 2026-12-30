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

class settings:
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


bot = settings.bot.Bot
amazon = settings.amazon.Amazon
Keywords = ("c","d","e","f","g","k","n","o","p","q","s","t","u","v","w","x","z")
delay = settings.bot.Delay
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
                return(i, j, k)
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
                return(i, j, k)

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

    def silentSave(i,j,k,chatId):
        try:
            with open('./data.pkl', 'wb') as f:
                pickle.dump([i, j, k], f)
            time.sleep(0.5)
        except Exception:
            pass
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
    if timeNow >= 8 and timeNow < 21:
        flag = 1
    else:
        flag = 0
    return(flag)

def master(chatId, SearchIndex):
    i, j, k = session.load(chatId)
    while True:
        try:
            while i <= 9:
                amazonResponse = amazon.ItemSearch(Keywords=Keywords[k], SearchIndex=SearchIndex, ItemPage=j)
                soup = BeautifulSoup(amazonResponse, "html5lib")

                for i in range(i + 1, 9):
                    if cutoffCheck() == 1:
                        itemLink = soup.find_all('detailpageurl')[i].get_text()# getting item link
                        pname = soup.find_all('title')[i].get_text()# getting item name
                        soup = BeautifulSoup(sourceScraper(itemLink),"html5lib")
                        price = soup.find('span', {"id": "priceblock_saleprice"}).get_text()# getting the item price
                        discount = soup.find('td', {"class": "a-span12 a-color-price a-size-base"}).get_text()# getting the item discount
                        discountQuality = stringManipulation(discount)

                        if price and discount and discountQuality>=10.00:
                            bot.sendMessage(chatId, f"*Categoria:* _{SearchIndex}_\n*Ricerca:* _{Keywords[k]}_\n\n{emoji.Mag} `Ho trovato un'offerta per il prodotto {i} nella pagina {j}.`", parse_mode='Markdown')
                            price = price.strip()# deleting space from price
                            discount = discount.strip()# deleting space from discount
                            itemLink = linkShortener(itemLink)# shorting the item link
                            bot.sendMessage(chat_id="@alloffersai", text=f'*{emoji.CheckMark} OFFERTA:*\n\n_{pname}_\n\n{emoji.MoneyBag} *Prezzo Scontato:* _{price}_\n\n{emoji.ArrowRight} {itemLink}\n\n{emoji.CheckMark} [Amazon Prime](https://amzn.to/2my0Yp5)\n\n{emoji.CheckMark} [Gruppo Telegram](https://t.me/joinchat/B0w-Uj6lb9NvmydeuFqsTQ)', parse_mode='Markdown')
                            session.save(i,j,k,chatId)
                            messageCountdown(chatId)
                    else:
                        bot.sendMessage(chatId,f"{emoji.Clock} _Arresto il loop delle offerte._", parse_mode='Markdown')
                        print(time.strftime(f"[%H:%M:%S] - Offers loop stopped"))
                        return

                j = j + 1
                i = 0

                if j == 5:
                    j = 1
                    i = 0
                    k = k + 1
                    if k == 16:
                        k = 0

        except AttributeError:
            sent = bot.sendMessage(chatId, f"*Categoria:* _{SearchIndex}_\n*Ricerca:* _{Keywords[k]}_\n\n{emoji.Mag} `Il prodotto {i} nella pagina {j} non ha offerte.`", parse_mode='Markdown')
            session.silentSave(i,j,k,chatId)
            time.sleep(0.5)
            bot.deleteMessage(telepot.message_identifier(sent))
        except IndexError:
            pass
        except Exception:
            pass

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

    try:
        if msgcontent.startswith("/man"):
            bot.sendMessage(chatId,f"*Manuale di Utilizzo del bot:*\n\n[/start] - _Avvia la ricerca dei prodotti,\n(/start categoria ricerca)._\n\n[/stop] - _Arresta il loop delle offerte._\n\n[/reset] - _Ripristina la sessione_", parse_mode='Markdown')

        if msgcontent.startswith("/start") and userid == settings.bot.AuthorizedId:
            msgcontent = msgcontent.split(" ")
            SearchIndex = msgcontent[1]
            master(chatId, SearchIndex)

        if msgcontent.startswith('/stop') and userid == settings.bot.AuthorizedId:
            bot.sendMessage(chatId,f"{emoji.Clock} _Arresto il loop delle offerte._", parse_mode='Markdown')
            exit()

        if msgcontent == "/reset" and userid == settings.bot.AuthorizedId:
            session.reset(chatId)
    except AttributeError:
        pass

# ####ENGINE#####
MessageLoop(bot, engine).run_as_thread()
print(time.strftime("[%x][%X] - Amazon Hound[v.0.2] Online"))
while True:
    pass
