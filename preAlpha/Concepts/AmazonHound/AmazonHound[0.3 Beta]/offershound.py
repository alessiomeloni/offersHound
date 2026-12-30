import time
import arrow
import emoji
import urllib3
import telepot
import requests
import unidecode
import bottlenose
import configparser
import pickle5 as pickle
from threading import Thread
from bs4 import BeautifulSoup
from pyshorteners import Shortener
from telepot.loop import MessageLoop
from telepot.namedtuple import InlineKeyboardMarkup, InlineKeyboardButton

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
    WhiteSquare = emoji.emojize(":white_small_square:", use_aliases=True)
    Plus = emoji.emojize(":heavy_plus_sign:", use_aliases=True)
    Back = emoji.emojize(":back:", use_aliases=True)
    Setup = emoji.emojize(":wrench:", use_aliases=True)
    Stop = emoji.emojize(":no_entry:", use_aliases=True)
    Like = emoji.emojize(":+1:", use_aliases=True)
    NoLike = emoji.emojize(":-1:", use_aliases=True)
    Warning = emoji.emojize(":warning:", use_aliases=True)
    Category = emoji.emojize(":abc:", use_aliases=True)
    Status = emoji.emojize(":bar_chart:", use_aliases=True)
    Exec = emoji.emojize(":arrows_counterclockwise:", use_aliases=True)
    Mode = emoji.emojize(":1234:", use_aliases=True)
    Manual = emoji.emojize(":large_orange_diamond:", use_aliases=True)
    Auto = emoji.emojize(":large_blue_diamond:", use_aliases=True)
    Watch = emoji.emojize(":watch:", use_aliases=True)
    Less = emoji.emojize(":heavy_multiplication_x:", use_aliases=True)

class settings:
    class bot:
        Token = parser.get('BotSettings', 'BotToken')
        Bot = telepot.Bot(Token)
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

#Bot
bot = settings.bot.Bot

#Amazon
amazon = settings.amazon.Amazon
keywords = ("c","d","e","f","g","k","n","o","p","q","s","t","u","v","w","x","z")

#BitLy
shortener = settings.bitly.Shortener

# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #

class session:
    def reset(queryId):
        bot.answerCallbackQuery(queryId, text=f"{emoji.Warning} Reset")
        i = 0
        j = 1
        k = 0
        with open("Data.pkl", "wb") as f:
            pickle.dump([i, j, k], f)
        with open("Offers.db", "w") as f:
            f.write("DbInit\n")

    def load():
        with open("Data.pkl", "rb") as f:
            i, j, k = pickle.load(f)
        return(i, j, k)

    def save(i,j,k):
        with open("Data.pkl", "wb") as f:
            pickle.dump([i, j, k], f)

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

# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #

class utils:
    def securityCheck(chatId, userId):
        if userId != settings.bot.AuthorizedId:
            if userId == "channel":
                pass
            else:
                bot.sendMessage(chatId,f"{emoji.Error} Non hai il permesso di usare questo bot", parse_mode='Markdown')

    def sourceScraper(url):
        source = requests.get(url).text
        return(source)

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

    def linkShortener(url):
        while True:
            try:
                shortenedLink = shortener.short(url)
                return(shortenedLink)
                break
            except Exception:
                pass

    def textFormatter(price, oldPrice, discount, itemLink):
        price = price.strip()# deleting space from price
        price = price.replace("\n","")
        price = price.replace("\t","")

        oldPrice = oldPrice.strip()
        oldPrice = oldPrice.replace("\n","")
        oldPrice = oldPrice.replace("\t","")

        discount = discount.strip()# deleting space from discount
        discount = discount.replace("\n","")
        discount = discount.replace("\t","")

        itemLink = utils.linkShortener(itemLink)# shorting the item link
        return(price, oldPrice, discount, itemLink)

    def sender(pName, price, oldPrice, discount, itemLink, img):
        with open('Files/channelsDb.db', 'r') as f:
            channelsDb = f.readlines()
            i=0
            while(i<len(channelsDb)):
                channelsDb[i] = channelsDb[i].strip("\n")
                bot.sendMessage(channelsDb[i], text=f"{emoji.Email} *{pName[0:99]}*\n\n{emoji.MoneyBag} *Prezzo attuale: {price}*\n{emoji.OldPrice} Prezzo precedente: {oldPrice}\n{emoji.Graphic} _{discount}_\n[{emoji.ArrowRight}]({img}) {itemLink}", parse_mode="Markdown")
                i=i+1

    def cutoffCheck():
        with open("Files/Time.settings","r") as f:
            activityHours = f.read()

        utc = arrow.utcnow()
        local = utc.to('Europe/Rome')
        timeNow = float(local.format("HH.mm"))

        activityHours = activityHours.split(" ")
        startTime = float(activityHours[0])
        stopTime = float(activityHours[1])

        if timeNow >= startTime and timeNow <= stopTime:
            flag = True
        else:
            flag = False
        return(flag)

    def hasNumbers(inputString):
        return any(char.isdigit() for char in inputString)

    def antiCrash():
        while True:
            bot.getMe()
            time.sleep(60)
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
class engine:
    def selector(chatId, queryId, searchIndex, minDiscount, mode, delay):
        if starter == True and utils.cutoffCheck() == True and mode == "auto":
            bot.answerCallbackQuery(queryId, text=f"{emoji.CheckMark} Loop delle offerte avviato")
            engine.autoSearchEngine(chatId, delay, searchIndex, minDiscount)
        elif utils.cutoffCheck() == False:
            bot.answerCallbackQuery(queryId, text=f"{emoji.Error} Orario di attività non consentito")

        if starter == True and mode == "manual":
            pass

    def autoSearchEngine(chatId, delay, searchIndex, minDiscount):
        global starter
        i, j, k = session.load()
        while True:
            while i <= 9:
                for i in range(i, 9):
                    while True:
                        try:
                            amazonResponse = amazon.ItemSearch(Keywords=keywords[k], SearchIndex=searchIndex, ItemPage=j)
                            soup = BeautifulSoup(amazonResponse, "html5lib")
                            itemLink = soup.find_all('detailpageurl')[i].get_text()# getting item links
                            pName = soup.find_all('title')[i].get_text()# getting item names
                            break
                        except IndexError:
                            k=k+1

                    soup = BeautifulSoup(utils.sourceScraper(itemLink),"html5lib")

                    if starter == False:
                        return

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
                            oldPrice = soup.find ('span', {"class": "a-text-strike"}).get_text()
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
                        try:
                            img = soup.find("div", {"class":"imgTagWrapper"}).find("img")
                            img = img["src"]
                            img = (img[0:60] + ".jpg")

                            imgCheck = requests.get(img)
                            if imgCheck.status_code == 400:
                                img = soup.find("div", {"class":"imgTagWrapper"}).find("img")
                                img = img["src"]
                        except AttributeError:
                            pass

                    if utils.cutoffCheck() == True and offersDb.check(pName) == True and flag == True and discountQuality>=minDiscount:
                        price, oldPrice, discount, itemLink = utils.textFormatter(price, oldPrice, discount, itemLink)
                        session.save(i,j,k)
                        offersDb.save(pName)
                        utils.sender(pName, price, oldPrice, discount, itemLink, img)
                        time.sleep(delay)
                    else:
                        if utils.cutoffCheck() == True:
                            session.save(i,j,k)
                            bot.sendChatAction(chatId, action="typing")
                        else:
                            starter = False

                j = j + 1
                i = 0

                if j == 5:
                    j = 1
                    i = 0
                    k = k + 1

                if k == len(keywords):
                    k = 0

def menu(chatId):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
               [InlineKeyboardButton(text=f'{emoji.Plus} Aggiungi Canale', callback_data='AddChannel')],
               [InlineKeyboardButton(text=f'{emoji.Less} Elimina Canale', callback_data='DeleteChannel')],
               [InlineKeyboardButton(text=f'{emoji.Setup} Setup', callback_data='Setup'),
               InlineKeyboardButton(text=f'{emoji.Status} Status', callback_data='Status')],
               [InlineKeyboardButton(text=f'{emoji.CheckMark} Start', callback_data='Start'),
               InlineKeyboardButton(text=f'{emoji.Warning} Reset', callback_data='Reset'),
               InlineKeyboardButton(text=f'{emoji.Stop} Stop', callback_data='Stop')]
               ])

    bot.sendMessage(chatId, f"*Benvenuto su OffersHound!*\n_Cosa posso fare?_\n\n{emoji.WhiteSquare} Pubblico in automatico le offerte di Amazon sul tuo canale\n{emoji.WhiteSquare} Puoi approvare i post che genero\n{emoji.WhiteSquare} Pubblico automaticamente le offerte con uno sconto superiore a un certo valore\n{emoji.WhiteSquare} Non ho limiti. Posso cercare offerte per ogni categoria presente su Amazon\n\n_Bot sviluppato da_ [Alessio](https://t.me/Alessio0A0)", reply_markup=keyboard, parse_mode='Markdown', disable_web_page_preview=True)

    global addChannelFlag, addKeywordFlag, addTimeFlag, addDelayFlag, addMinDiscount
    addChannelFlag = False
    addKeywordFlag = False
    addTimeFlag = False
    addDelayFlag = False
    addMinDiscount = False

def backToMenu(chatId):
    backToMenukeyboard = InlineKeyboardMarkup(inline_keyboard=[
                         [InlineKeyboardButton(text=f'{emoji.Back} Torna al Menu', callback_data='BackToMenu')],
                         ])
    return(backToMenukeyboard)

# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #

class channel:
    def Menu(chatId):
        backToMenukeyboard = backToMenu(chatId)
        bot.sendMessage(chatId,"Per aggiungere un canale segui questi passaggi:\n\n*1.* Aggiungi @OffersHound come *ADMIN* del canale\n\n*2.* Inviami la @ del canale\nEx: @alloffersai", reply_markup=backToMenukeyboard, parse_mode="Markdown")

        global addChannelFlag
        addChannelFlag = True

    def Adder(chatId, msgContent):
        global addChannelFlag
        if addChannelFlag == True:
            if msgContent.startswith("@"):
                channelToAdd = msgContent
                try:
                    sent = bot.sendMessage(channelToAdd,f"Nice to meet you {channelToAdd}", disable_notification=True)
                    bot.deleteMessage(telepot.message_identifier(sent))
                    amIIntoTheChannel = True

                    with open('Files/channelsDb.db', 'r') as f:
                        channelsDb = f.readlines()
                        i=0
                        while(i<len(channelsDb)):
                            if channelToAdd+"\n" == channelsDb[i]:
                                amIIntoTheChannel = "alreadyAdded"
                            i=i+1
                except telepot.exception.TelegramError:
                    amIIntoTheChannel = False

                if amIIntoTheChannel == "alreadyAdded":
                    bot.sendMessage(chatId,f"Il canale {channelToAdd} è già stato aggiunto")

                if amIIntoTheChannel == False:
                    bot.sendMessage(chatId,f"Non trovo {channelToAdd}.\nHai seguito il passo 1?")

                if amIIntoTheChannel == True:
                    with open('Files/channelsDb.db', 'a') as f:
                        f.write(f"{channelToAdd}\n")

                    backToMenukeyboard = backToMenu(chatId)
                    bot.sendMessage(chatId,f"Il canale {channelToAdd} è stato aggiunto correttamente!", reply_markup=backToMenukeyboard)

                    addChannelFlag = False
            else:
                bot.sendMessage(chatId,f"{msgContent}, non è un canale")

    def Delete(chatId):
        pass
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #

class setup:
    def Menu(chatId, queryId):
        bot.answerCallbackQuery(queryId, text=f"{emoji.Setup} Setup")

        setupKeyboard = InlineKeyboardMarkup(inline_keyboard=[
                   [InlineKeyboardButton(text=f'{emoji.Mode} Modalità', callback_data='Mode')],
                   [InlineKeyboardButton(text=f'{emoji.Category} Categoria di ricerca', callback_data='SearchIndexSetup')],
                   [InlineKeyboardButton(text=f'{emoji.Mag} Termine di ricerca', callback_data='KeywordSetup')],
                   [InlineKeyboardButton(text=f'{emoji.Graphic} Sconto minimo accettato', callback_data='minDiscountSetup')],
                   [InlineKeyboardButton(text=f'{emoji.Clock} Orario di attività', callback_data='TimeSetup')],
                   [InlineKeyboardButton(text=f'{emoji.Watch} Delay', callback_data='DelaySetup')],
                   [InlineKeyboardButton(text=f'{emoji.Back} Torna al Menu', callback_data='BackToMenu')]
                   ])
        bot.sendMessage(chatId,"Benvenuto nel setup di Offers Hound!\nCosa vuoi impostare?", reply_markup=setupKeyboard, parse_mode="Markdown")

        global addChannelFlag, addKeywordFlag, addTimeFlag, addDelayFlag, addMinDiscount
        addChannelFlag = False
        addKeywordFlag = False
        addTimeFlag = False
        addDelayFlag = False
        addMinDiscount = False

    def backToSetupMenu(chatId):
        backToSetupkeyboard = InlineKeyboardMarkup(inline_keyboard=[
                             [InlineKeyboardButton(text=f'{emoji.Back} Torna al Setup', callback_data='Setup')],
                             ])
        return(backToSetupkeyboard)

    def SearchIndex(chatId, queryId):
        searchIndexList = InlineKeyboardMarkup(inline_keyboard=[
                   [InlineKeyboardButton(text=f'Tutte le categorie', callback_data='Category: All')],
                   [InlineKeyboardButton(text=f'Abbigliamento', callback_data='Category: Apparel')],
                   [InlineKeyboardButton(text=f'Auto e Moto', callback_data='Category: Automotive')],
                   [InlineKeyboardButton(text=f'Prima infanzia', callback_data='Category: Baby')],
                   [InlineKeyboardButton(text=f'Bellezza', callback_data='Category: Beauty')],
                   [InlineKeyboardButton(text=f'Libri', callback_data='Category: Books')],
                   [InlineKeyboardButton(text=f'Film e TV', callback_data='Category: DVD')],
                   [InlineKeyboardButton(text=f'Elettronica', callback_data='Category: Electronics')],
                   [InlineKeyboardButton(text=f'Giardino e giardinaggio', callback_data='Category: Garden')],
                   [InlineKeyboardButton(text=f'Alimentari e cura della casa', callback_data='Category: Grocery')],
                   [InlineKeyboardButton(text=f'Handmade', callback_data='Category: Handmade')],
                   [InlineKeyboardButton(text=f'Cura della Persona', callback_data='Category: HealthPersonalCare')],
                   [InlineKeyboardButton(text=f'Gioielli', callback_data='Category: Jewelry')],
                   [InlineKeyboardButton(text=f'Casa e cucina', callback_data='Category: Kitchen')],
                   [InlineKeyboardButton(text=f'Illuminazione', callback_data='Category: Lighting')],
                   [InlineKeyboardButton(text=f'Valigeria', callback_data='Category: Luggage')],
                   [InlineKeyboardButton(text=f'Cancelleria e prodotti per ufficio', callback_data='Category: OfficeProducts')],
                   [InlineKeyboardButton(text=f'Informatica', callback_data='Category: PCHardware')],
                   [InlineKeyboardButton(text=f'Scarpe e borse', callback_data='Category: Shoes')],
                   [InlineKeyboardButton(text=f'Sport e tempo libero', callback_data='Category: SportingGoods')],
                   [InlineKeyboardButton(text=f'Fai da te', callback_data='Category: Tools')],
                   [InlineKeyboardButton(text=f'Videogiochi', callback_data='Category: VideoGames')],
                   [InlineKeyboardButton(text=f'Orologi', callback_data='Category: Watches')],
                   [InlineKeyboardButton(text=f'{emoji.Back} Torna al Setup', callback_data='Setup')]
                   ])
        with open('Files/SearchIndex.settings', 'r') as f:
            searchIndex = f.read()
        bot.sendMessage(chatId,f"*Categoria di ricerca*\nQua puoi scegliere la categoria di prodotto che ti interessa.\n\n*Attuale:* _{searchIndex}_", reply_markup=searchIndexList, parse_mode="Markdown")

    def SearchIndexSaver(queryId, queryData):
        searchIndexList = ("Category: All","Category: Apparel","Category: Automotive","Category: Baby",
                           "Category: Beauty","Category: Books","Category: DVD","Category: Electronics",
                           "Category: Garden","Category: Grocery","Category: Handmade","Category: HealthPersonalCare",
                           "Category: Jewelry","Category: Kitchen","Category: Lighting","Category: Luggage",
                           "Category: OfficeProducts","Category: PCHardware","Category: Shoes","Category: SportingGoods",
                           "Category: Tools","Category: VideoGames","Category: Watches")
        i=0
        for i in range(i, len(searchIndexList)):
            if queryData == searchIndexList[i]:
                searchIndex = queryData.replace("Category: ","")
                with open('Files/SearchIndex.settings', 'w') as f:
                    f.write(searchIndex)
                bot.answerCallbackQuery(queryId, text=f"{emoji.CheckMark} Categoria salvata")

    def Keyword(chatId, queryId):
        with open('Files/Keyword.settings', 'r') as f:
            Keyword = f.read()

        backToSetupKeyboard = setup.backToSetupMenu(chatId)
        bot.sendMessage(chatId,f"*Termine di ricerca*\nAdesso invia il termine di ricerca che ti interessa.\nIo cercherò le offerte in base a quello che mi dici tu!\n\n*Attuale:* _{Keyword}_", reply_markup=backToSetupKeyboard, parse_mode="Markdown")

        global addKeywordFlag
        addKeywordFlag = True

    def KeywordAdder(chatId, msgContent):
        global addKeywordFlag
        if addKeywordFlag == True:
            Keyword = msgContent
            with open('Files/Keyword.settings', 'w') as f:
                f.write(Keyword)

            backToSetupKeyboard = setup.backToSetupMenu(chatId)
            bot.sendMessage(chatId,"Termine di ricerca Impostato", reply_markup=backToSetupKeyboard, parse_mode="Markdown")

            addKeywordFlag = False


    def Time(chatId, queryId):
        with open ("Files/Time.settings") as f:
            time = f.read()
        time = time.replace(".",":")
        time = time.split(" ")

        backToSetupKeyboard = setup.backToSetupMenu(chatId)
        bot.sendMessage(chatId,f"*Orario di attività*\nQuando vuoi che incominci a postare e quando vuoi che mi fermi?\n\nEsempio: dalle 8:00 alle 21:30\n\n*Attuale:* _dalle {time[0]} alle {time[1]}_", reply_markup=backToSetupKeyboard, parse_mode="Markdown")

        global addTimeFlag
        addTimeFlag = True

    def TimeAdder(chatId, msgContent):
        global addTimeFlag
        if addTimeFlag == True:
            msgContent = msgContent.lower()
            if utils.hasNumbers(msgContent) == True:
                time = msgContent
                time = time.replace("dalle ","")
                time = time.replace(":", ".")
                time = time.replace("alle", " ")
                time = time.split()

                if time[0] == time[1]:
                    bot.sendMessage(chatId,"L'orario di inizio posting sembra essere ugaule a quello di fine posting")
                else:
                    with open("Files/Time.settings","w") as f:
                        f.write(f"{time[0]} {time[1]}")

                    backToSetupKeyboard = setup.backToSetupMenu(chatId)
                    bot.sendMessage(chatId,"Orario di attività Impostato", reply_markup=backToSetupKeyboard, parse_mode="Markdown")

                    addTimeFlag = False
            elif utils.hasNumbers(msgContent) == False:
                bot.sendMessage(chatId,"Forse hai dimenticato qualcosa")

    def Mode(chatId, queryId):
        modeKeyboard = InlineKeyboardMarkup(inline_keyboard=[
                   [InlineKeyboardButton(text=f'{emoji.Manual} Manuale', callback_data='manual')],
                   [InlineKeyboardButton(text=f'{emoji.Auto} Automatica', callback_data='auto')],
                   [InlineKeyboardButton(text=f'{emoji.Back} Torna al Setup', callback_data='Setup')]
                   ])
        with open("Files/Mode.settings","r") as f:
            mode = f.read()
        bot.sendMessage(chatId, f"*Modalità*\n*Automatica:* In questa modalità sarà il bot a occuparsi del temnrine di ricerca ma rispetterà la categoria di ricerca da te scelta. Non ti sarà richiesta una conferma per ogni post.\n\n*Manuale:* In questa modalità sarai tu a occuparti del termeine di ricerca e della categoria di ricerca. Ti sarà richiesta un conferma per ogni offerta.\n\n*Attuale:* _{mode}_", reply_markup=modeKeyboard, parse_mode="Markdown")

    def ModeSaver(queryData, queryId):
        if queryData == "manual":
            with open("Files/Mode.settings","w") as f:
                f.write("manual")
            bot.answerCallbackQuery(queryId, f"{emoji.Manual} Manuale")
        if queryData == "auto":
            with open("Files/Mode.settings","w") as f:
                    f.write("auto")
            bot.answerCallbackQuery(queryId, f"{emoji.Auto} Automatica")

    def Delay(chatId, queryId):
        with open("Files/Delay.settings", "r") as f:
            delay = f.read()
        backToSetupKeyboard = setup.backToSetupMenu(chatId)
        bot.sendMessage(chatId, f"*Delay*\nOgni quanto tempo devo pubblicare un post?\n\n*Minimo 100s = 1.6 min*\n\nDimmelo ora in chat espresso in secondi!\n\n*Attuale:* _{delay}s_", reply_markup=backToSetupKeyboard, parse_mode="Markdown")

        global addDelayFlag
        addDelayFlag = True

    def delayAdder(chatId, msgContent):
        global addDelayFlag
        if addDelayFlag == True:
            delay = msgContent
            if utils.hasNumbers(delay) == True:
                try:
                    delay = int(delay)
                    eFlag = False
                except ValueError:
                    bot.sendMessage(chatId,"Carattere non consentito")
                    eFlag = True
                if eFlag == False:
                    if delay > 100:
                        with open("Files/Delay.settings", "w") as f:
                            f.write(f"{delay}")
                        backToSetupKeyboard = setup.backToSetupMenu(chatId)
                        bot.sendMessage(chatId, "Delay Impostato correttamente", reply_markup=backToSetupKeyboard)
                        addDelayFlag = False
                    elif delay < 100:
                        bot.sendMessage(chatId,"Il valore che hai inserito è troppo basso.\n\n*Il minimo consentito è 100s*", parse_mode="Markdown")
            else:
                bot.sendMessage(chatId,"Hai dimenticato qualcosa?")

    def minDiscount(chatId, queryId):
        with open("Files/MinDiscount.settings", "r") as f:
            minDiscount = float(f.read())

        backToSetupKeyboard = setup.backToSetupMenu(chatId)
        bot.sendMessage(chatId, f"*Sconto minimo accettato*\nOra inviami il valore minimo per il quale vorresti cercare offerte.\nEx. se scrivi 10 cercherò tutti i prodotti che avranno uno sconto uguale o maggiore di €10.\n\n*Attuale:* _€{minDiscount}_", reply_markup=backToSetupKeyboard, parse_mode="Markdown")

        global addMinDiscount
        addMinDiscount = True

    def minDiscountSaver(chatId, msgContent):
        global addMinDiscount
        if addMinDiscount == True:
            minDiscount = msgContent
            if utils.hasNumbers(minDiscount) == True:
                try:
                    minDiscount = int(minDiscount)
                    eFlag = False
                except ValueError:
                    bot.sendMessage(chatId,"Carattere non consentito")
                    eFlag = True
                if eFlag == False:
                    with open("Files/MinDiscount.settings", "w") as f:
                        f.write(f"{minDiscount}")
                    backToSetupKeyboard = setup.backToSetupMenu(chatId)
                    bot.sendMessage(chatId, "Sconto minimo Impostato correttamente", reply_markup=backToSetupKeyboard)
                    addMinDiscount = False
            else:
                bot.sendMessage(chatId,"Hai dimenticato qualcosa?")

# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #

class botUtils:
    def status(chatId, queryId):
        bot.answerCallbackQuery(queryId,f"{emoji.Status} Status")
        global starter
        with open("Files/SearchIndex.settings","r") as f:
            searchIndex = f.read()
        with open("Files/Keyword.settings","r") as f:
            keyword = f.read()
        with open("Files/Time.settings","r") as f:
            activityHours = f.read()
        activityHours = activityHours.replace(".",":")
        activityHours = activityHours.split(" ")

        with open("Files/Mode.settings","r") as f:
            mode = f.read()

        with open("Files/Delay.settings","r") as f:
            delay = f.read()

        with open("Files/MinDiscount.settings", "r") as f:
            minDiscount = float(f.read())

        if starter == True:
            amIActive = "Si"
        else:
            amIActive = "No"

        backToMenukeyboard = backToMenu(chatId)
        bot.sendMessage(chatId,f"{emoji.Status} *Stato del bot*\n\n*{emoji.Mode} Modalità:* _{mode}_\n*{emoji.Category} Categoria:* _{searchIndex}_\n*{emoji.Mag} Keyword:* _{keyword}_\n*{emoji.Graphic} Sconto minimo:* _€{minDiscount}_\n*{emoji.Clock} Attivo:* _Dalle {activityHours[0]} alle {activityHours[1]}_\n*{emoji.Watch} Delay:* _{delay}s_\n{emoji.Exec} *In esecuzione:* _{amIActive}_", reply_markup=backToMenukeyboard, parse_mode="Markdown")

# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #
# -.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-..-.-.-.-.-.-.-.-.-.-.-.-.-.-.- #

def start(chatId, queryId):
    global starter
    with open("Files/SearchIndex.settings", "r") as f:
        searchIndex = f.read()
    with open ("Files/Mode.settings","r") as f:
        mode = f.read()
    with open ("Files/Delay.settings","r") as f:
        delay = int(f.read())
    with open("Files/MinDiscount.settings", "r") as f:
        minDiscount = float(f.read())
    if starter == False:
        starter = True
        Thread(target=engine.selector, args=(chatId, queryId, searchIndex, minDiscount, mode, delay)).start()
    elif starter == True:
        bot.answerCallbackQuery(queryId, text=f"{emoji.Error} Loop delle offerte già in esecuzione")

def stop(chatId, queryId):
    global starter
    if starter == True:
        starter = False
        bot.answerCallbackQuery(queryId, text=f"{emoji.Stop} Loop delle offerte fermato")
    elif starter == False:
        bot.answerCallbackQuery(queryId, text=f"{emoji.Error} Loop delle offerte già fermato")

addChannelFlag = False
addKeywordFlag = False
addTimeFlag = False
starter = False
addDelayFlag = False
addMinDiscount = False

def on_chat_message(msg):
    contentType, chatType, chatId = telepot.glance(msg)
    if chatType == "channel":
        #########################
        channelName = msg['chat']['title']
        username = msg['chat']['username']
        #########################
        userId = "channel"
        #########################
        messageId = msg['message_id']
        if contentType == "document":
            msgContent = "Document"
        elif contentType == "photo":
            msgContent = "Photo"
        else:
            msgContent = msg['text']
        #########################
        try:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: {msgContent}"))
        except UnicodeEncodeError:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: I can't encode this message*"))
    else:
        #########################
        userId = msg['from']['id']
        username = msg['from']['username']
        #########################
        messageId = msg['message_id']
        if contentType == "document":
            msgContent = "Document"
        elif contentType == "photo":
            msgContent = "Photo"
        else:
            try:
                msgContent = msg['text']
            except KeyError:
                msgContent = "Telegram service Message"
        #########################
        try:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: {msgContent}"))
        except UnicodeEncodeError:
            print(time.strftime(f"[%H:%M:%S] - Received an input by @{username}: I can't encode this message*"))

    utils.securityCheck(chatId, userId)

    if msgContent == "/start" and userId == settings.bot.AuthorizedId:
        menu(chatId)

    channel.Adder(chatId, msgContent)
    setup.KeywordAdder(chatId, msgContent)
    setup.TimeAdder(chatId, msgContent)
    setup.delayAdder(chatId, msgContent)
    setup.minDiscountSaver(chatId, msgContent)

def on_callback_query(msg):
    queryId, chatId, queryData = telepot.glance(msg, flavor='callback_query')
    if queryData == "BackToMenu":
        menu(chatId)

    if queryData == "AddChannel":
        channel.Menu(chatId)

    if queryData == "DeleteChannel":
        channel.Delete(chatId)

    if queryData == "Setup":
        setup.Menu(chatId, queryId)

    if queryData == "Status":
        botUtils.status(chatId, queryId)

    if queryData == "Start":
        start(chatId, queryId)

    if queryData == "Reset":
        session.reset(queryId)

    if queryData == "Stop":
        stop(chatId, queryId)

    if queryData == "SearchIndexSetup":
        setup.SearchIndex(chatId, queryId)

    if queryData == "KeywordSetup":
        setup.Keyword(chatId, queryId)

    if queryData == "TimeSetup":
        setup.Time(chatId, queryId)

    if queryData == "Mode":
        setup.Mode(chatId, queryId)

    if queryData == "DelaySetup":
        setup.Delay(chatId, queryId)

    if queryData == "minDiscountSetup":
        setup.minDiscount(chatId, queryId)

    setup.SearchIndexSaver(queryId, queryData)
    setup.ModeSaver(queryData, queryId)

# ####ENGINE#####
MessageLoop(bot, {'chat': on_chat_message,
                  'callback_query': on_callback_query}).run_as_thread()
print(time.strftime("[%x][%X] - Offers Hound[v.0.4, Beta 6] Online"))

while True:
    try:
        utils.antiCrash()
    except (urllib3.exceptions.MaxRetryError, urllib3.exceptions.ProtocolError, ConnectionResetError):
        print(time.strftime("[%x][%X] - AntiCrash: Reconnecting"))
