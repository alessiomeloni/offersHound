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
delay = settings.bot.Delay
amazon = settings.amazon.Amazon
shortener = settings.bitly.Shortener


def SessionReset(chatId):
    sent = bot.sendMessage(chatId, f"{emoji.Loading} `Ripristino della sessione.`", parse_mode='Markdown')
    i = 0
    j = 1
    with open('./data.pkl', 'wb') as f:
        pickle.dump([i, j], f)
    time.sleep(1)
    edit = telepot.message_identifier(sent)
    bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata ripristinata.`", parse_mode='Markdown')

def sessionLoader(chatId):
    while True:
        try:
            sent = bot.sendMessage(chatId, f"{emoji.Loading} `Carico la sessione.`", parse_mode='Markdown')
            with open('data.pkl', 'rb') as f:
                i, j = pickle.load(f)
            time.sleep(1)
            edit = telepot.message_identifier(sent)
            bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata caricata.`", parse_mode='Markdown')
            return(i, j)
        except Exception as error:
            sent = bot.sendMessage(chatId, f"{emoji.Error} `ERRORE: {error}`", parse_mode='Markdown')
            i = 0
            j = 1
            with open('data.pkl', 'wb') as f:
                pickle.dump([i, j], f)
            time.sleep(1)
            edit = telepot.message_identifier(sent)
            bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata ripristinata.`", parse_mode='Markdown')
            return(i, j)

def sessionSaving(i,j,chatId):
    try:
        sent = bot.sendMessage(chatId, f"{emoji.Loading} `Salvo la sessione.`", parse_mode='Markdown')
        with open('./data.pkl', 'wb') as f:
            pickle.dump([i, j], f)
        time.sleep(1)
        edit = telepot.message_identifier(sent)
        bot.editMessageText(edit, f"{emoji.CheckMark} `La sessione è stata salvata.`", parse_mode='Markdown')
    except Exception as error:
        bot.sendMessage(chatId, f"{emoji.Error} `ERRORE: {error}`", parse_mode='Markdown')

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

def master(chatId, SearchIndex, Keywords):
    i, j = sessionLoader(chatId)
    while True:
        try:
            while i <= 9:
                amazonResponse = amazon.ItemSearch(Keywords=Keywords, SearchIndex=SearchIndex, ItemPage=j)
                soup = BeautifulSoup(amazonResponse, "html5lib")
                for i in range(i + 1, 9):
                    itemLink = soup.find_all('detailpageurl')[i].get_text()# getting item link
                    pname = soup.find_all('title')[i].get_text()# getting item name
                    soup = BeautifulSoup(sourceScraper(itemLink),"html5lib")
                    price = soup.find('span', {"id": "priceblock_saleprice"}).get_text()# getting the item price
                    discount = soup.find('td', {"class": "a-span12 a-color-price a-size-base"}).get_text()# getting the item discount
                    discountQuality = stringManipulation(discount)

                    if price and discount and discountQuality>=10.00:
                        sent = bot.sendMessage(chatId, f"*Categoria:* _{SearchIndex}_\n\n{emoji.Mag} `Ho trovato un'offerta per il prodotto {i} nella pagina {j}.`", parse_mode='Markdown')
                        price = price.strip()# deleting space from price
                        discount = discount.strip()# deleting space from discount
                        itemLink = linkShortener(itemLink)# shorting the item link
                        bot.sendMessage(chat_id= "@alloffersai", text=f'*{emoji.CheckMark} OFFERTA:*\n\n_{pname}_\n\n{emoji.MoneyBag} *Prezzo:* _{price}_\n\n{emoji.ArrowRight} {itemLink}\n\n{emoji.CheckMark} [Amazon Prime](https://amzn.to/2my0Yp5)\n\n{emoji.CheckMark} [Gruppo Telegram](http://bit.ly/AllCommunity)', parse_mode='Markdown')
                        sessionSaving(i,j,chatId)
                        messageCountdown(chatId)
                    else:
                        i = i + 1

                j = j + 1
                i = 0

                if j == 11:
                    bot.sendMessage(chatId, f"*Categoria:* _{SearchIndex}_\n\n{emoji.Mag} `Tutte le possibili offerte per il terimine di ricerca {Keywords}, sono state inviate nel canale.\n\nLa sessione sarà ripristinata.`", parse_mode='Markdown')
                    SessionReset(chatId)
                    exit()

        except AttributeError:
            sent = bot.sendMessage(chatId, f"*Categoria:* _{SearchIndex}_\n\n{emoji.Mag} `Il prodotto {i} nella pagina {j} non ha offerte.`", parse_mode='Markdown')
            time.sleep(1)
            bot.deleteMessage(telepot.message_identifier(sent))
        except IndexError:
            pass
        except Exception:
            pass

def securityCheck(chatId, userid):
    if userid != settings.bot.AuthorizedId:
        bot.sendMessage(chatId,f"{emoji.Error} _Non hai il permesso di usare questo bot._", parse_mode='Markdown')

# ####ENGINE#####
def engine(msg):
    while True:
        try:
            contentType, chatType, chatId = telepot.glance(msg)
            msgcontent = msg['text']
            userid = msg['from']['id']
            print(time.strftime(f"[%H:%M:%S] - Received an input by {userid}: {msgcontent}"))
            break
        except Exception:
            break

    securityCheck(chatId, userid)

    if msgcontent.startswith("/man"):
        bot.sendMessage(chatId,f"*Manuale di Utilizzo del bot:*\n\n[/start] - _Avvia la ricerca dei prodotti,\n(/start categoria ricerca)._\n\n[/stop] - _Arresta il loop delle offerte._\n\n[/reset] - _Ripristina la sessione_", parse_mode='Markdown')

    if msgcontent.startswith("/start") and userid == settings.bot.AuthorizedId:
        try:
            msgcontent = msgcontent.split(" ")
            SearchIndex = msgcontent[1]
            Keywords = msgcontent[2]
            master(chatId, SearchIndex, Keywords)
        except Exception:
            bot.sendMessage(chatId,f"{emoji.Error} _Errore di sintassi._", parse_mode='Markdown')


    if msgcontent.startswith('/stop') and userid == settings.bot.AuthorizedId:
        bot.sendMessage(chatId,f"{emoji.Loading} _Arresto il loop delle offerte._", parse_mode='Markdown')
        exit()

    if msgcontent == "/reset" and userid == settings.bot.AuthorizedId:
        SessionReset(chatId)

# ####ENGINE#####
MessageLoop(bot, engine).run_as_thread()
print(time.strftime("[%x][%X] - Online"))
while True:
    pass
