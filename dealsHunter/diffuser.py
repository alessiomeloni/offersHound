import os
import re
import time
import locale
import ujson
import emoji
import random
import tweepy
import logging
import asyncio
import platform
from datetime import datetime
from aiogram import Bot, Dispatcher, executor, types, exceptions

######## Hunters ########
import modules.amazon as amazon
# import modules.gearbest as gearbest
# import modules.ebay as ebay
######## Hunters ########

######## Logging Config ########
FORMAT = ('[%(asctime)s] - %(levelname)s : %(message)s')
logging.basicConfig(format=FORMAT, level=logging.INFO)
######## Logging Config ########

class emoji:
    Email      = emoji.emojize(":envelope_with_arrow:", use_aliases=True)
    MoneyBag   = emoji.emojize(":moneybag:", use_aliases=True)
    OldPrice   = emoji.emojize(":x:", use_aliases=True)
    Graphic    = emoji.emojize(":chart_with_downwards_trend:", use_aliases=True)
    ArrowRight = emoji.emojize(":arrow_right:", use_aliases=True)
    Error      = emoji.emojize(":red_circle:", use_aliases=True)
    NoProblem  = emoji.emojize(":white_circle:", use_aliases=True)
    Boom       = emoji.emojize(":boom:", use_aliases=True)
    Asterisk   = emoji.emojize(":eight_spoked_asterisk:", use_aliases=True)
    CheckMark  = emoji.emojize(":white_check_mark:", use_aliases=True)
    Smiley     = emoji.emojize(":smiley:", use_aliases=True)
    Wrench     = emoji.emojize(":wrench:" , use_aliases=True)
    Home       = emoji.emojize(":house:", use_aliases=True)
    Watch      = emoji.emojize(":watch:", use_aliases=True)
    Bolt       = emoji.emojize(":nut_and_bolt:", use_aliases=True)
    Info       = emoji.emojize(":information_source:️", use_aliases=True)
    Dog        = emoji.emojize(":dog2:", use_aliases=True)
    Loading    = emoji.emojize(":arrows_counterclockwise:", use_aliases=True)
    UpTime     = emoji.emojize(":zap:", use_aliases=True)

class diffuser:
    input           = None
    query           = None
    refresh         = None
    inputSwitch     = None
    dealsMasterFlag = False

    #########################################
    ############ Affilitions Tag ############
    ebayTag       = None
    amazonTag     = None
    bangoodTag    = None
    gearbestTag   = None
    aliExpressTag = None
    ############ Affilitions Tag ############
    #########################################

    #############################
    ############ API ############
    bitlyToken               = None
    twitterBot               = None
    twitterAPIkey            = None
    twitterAPIsecretkey      = None
    twitterAccessToken       = None
    twitterAccesstokensecret = None
    ############ API ############
    #############################

    #####################################
    ############ System Vars ############
    timeStone      = time.time()
    delay          = None
    channel        = None
    keywords       = None
    stopTime       = None
    startTime      = None
    discountOffset = None
    ############ System Vars ############
    #####################################

    #################################
    ######## Instagram Setup ########
    igBot      = None
    igUsername = None
    igPassword = None
    ######## Instagram Setup ########
    #################################

    def __init__(self, debug, telegramBotToken, adminID):
        self.debug = debug
        self.adminID = adminID
        self.telegramBotToken = telegramBotToken
        self.flushConfig()
        self.checkList()

        ###############################
        ######## Twitter Setup ########
        if self.twitterAPIkey and self.twitterAPIsecretkey and self.twitterAccessToken and self.twitterAccesstokensecret:
            auth = tweepy.OAuthHandler(self.twitterAPIkey, self.twitterAPIsecretkey)
            auth.set_access_token(self.twitterAccessToken, self.twitterAccesstokensecret)
            self.twitterBot = tweepy.API(auth)
        ######## Twitter Setup ########
        ###############################

        ####################################
        ######## Telegram bot Setup ########
        self.bot = Bot(token=self.telegramBotToken)
        self.dp = Dispatcher(self.bot)
        ######## Handlers ########
        self.dp.register_message_handler(self.main, lambda message: message.from_user.id == self.adminID, commands=['start','menu'])
        self.dp.register_message_handler(self.msgGateway, lambda msg: msg.text.lower())
        self.dp.register_callback_query_handler(self.queryGateway, lambda callback_query: True)
        ######## Handlers ########
        executor.start_polling(self.dp, timeout=300, skip_updates=True)
        ######## Telegram bot Setup ########
        ####################################

    def getOS(self):
        return platform.system()

    def checkList(self):
        while True:
            hostname = "1.1.1.1"
            if self.getOS() == "Linux":
                cmd = "ping -c 1 "
            if self.getOS() == "Windows":
                cmd = "ping -n 1 "

            response = os.system(cmd + hostname)

            if response == 0:
              logging.info("NETWORK:\t[ONLINE]")
              break
            else:
              logging.warning("NETWORK:\t[OFFLINE]")
              time.sleep(1)

    def getUptime(self):
        # Subtracting the the epoch saved at the script start, from the current epoch
        # so i can know how much time is passed
        uptime = int(time.time() - self.timeStone)
        uptimeStr = ""

        day = uptime // (24 * 3600)
        uptime = uptime % (24 * 3600)
        hour = uptime // 3600
        uptime %= 3600
        minutes = uptime // 60
        uptime %= 60
        seconds = uptime

        if seconds:
            uptimeStr = (f"{seconds} Secondi")
        if seconds and minutes:
            uptimeStr = (f"{minutes} Minuti e {seconds} Secondi")
        if seconds and minutes and hour:
            uptimeStr = (f"{hour} Ore, {minutes} Minuti e {seconds} Secondi")
        if seconds and minutes and hour and day:
            uptimeStr = (f"{day} Giorni, {hour} Ore, {minutes} Minuti e {seconds} Secondi")

        return uptimeStr

    def flushConfig(self):
        # classAttributes = [a for a in dir(self) if not a.startswith('__') and not callable(getattr(self, a))]
        # jsonAttributes = ['ebayTag', 'amazonTag', 'bangoodTag', 'gearbestTag',
        #                     'aliExpressTag', 'bitlyToken', 'twitterAPIkey', 'twitterAPIsecretkey',
        #                     'twitterAccessToken', 'twitterAccesstokensecret', 'delay', 'channel',
        #                     'keywords', 'discountOffset', 'startTime', 'stopTime',
        #                     'igUsername', 'igPassword']
        # for classAttr, jsonAttr in zip(classAttributes, jsonAttributes):
        #     try:
        #         classAttr = data[jsonAttr]
        #     except KeyError:
        #         pass

        ######## Locale Config ########
        if self.getOS() == "Linux":
            local = "it_IT.UTF-8"
        if self.getOS() == "Windows":
            local = "it"
        locale.setlocale(locale.LC_TIME, local)
        ######## Locale Config ########

        with open(f'data/botConfigs/{self.adminID}.json', 'r') as f:
            data = ujson.load(f)
            data = data['diffuser'][0]
        try:
            self.ebayTag                  = data['ebayTag']
        except KeyError: pass
        try:
            self.amazonTag                = data['amazonTag']
        except KeyError: pass
        try:
            self.bangoodTag               = data['bangoodTag']
        except KeyError: pass
        try:
            self.gearbestTag              = data['gearbestTag']
        except KeyError: pass
        try:
            self.aliExpressTag            = data['aliExpressTag']
        except KeyError: pass
        try:
            self.bitlyToken               = data['bitlyToken']
        except KeyError: pass
        try:
            self.twitterAPIkey            = data['twitterAPIkey']
        except KeyError: pass
        try:
            self.twitterAPIsecretkey      = data['twitterAPIsecretkey']
        except KeyError: pass
        try:
            self.twitterAccessToken       = data['twitterAccessToken']
        except KeyError: pass
        try:
            self.twitterAccesstokensecret = data['twitterAccesstokensecret']
        except KeyError: pass
        try:
            self.delay                    = data['delay']
        except KeyError: pass
        try:
            self.channel                  = data['channel']
        except KeyError: pass
        try:
            self.keywords                 = data['keywords']
        except KeyError: pass
        try:
            self.discountOffset           = data['discountOffset']
        except KeyError: pass
        try:
            self.startTime                = data['startTime']
        except KeyError: pass
        try:
            self.stopTime                 = data['stopTime']
        except KeyError: pass
        try:
            self.igUsername               = data['igUsername']
        except KeyError: pass
        try:
            self.igPassword               = data['igPassword']
        except KeyError: pass

    def homeButtons(self):
        keyboard_markup = types.InlineKeyboardMarkup()

        home = (
            (f'{emoji.Home} Home', 'main'),
        )
        homeRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in home)

        return homeRowBtns

    async def settingsLoader(self, target, input):
        with open(f'data/botConfigs/{self.adminID}.json', 'r+') as f:
            data = ujson.load(f)
            data['diffuser'][0][target] = input
            f.seek(0)
            ujson.dump(data, f, indent=4)
            f.truncate()
        self.flushConfig()

    async def speaker(self, data):
        maxRetries = 4

        if data.coupon[0]:
            if data.coupon[1] == "€":
                data.oldPrice = data.price - data.coupon[0]
            if data.coupon[1] == "%":
                data.oldPrice = (data.price/100)*data.coupon[0]
                data.oldPrice = data.price - data.oldPrice

            data.oldPrice = round(data.oldPrice, 2)

        if self.channel:
            for retry in range(maxRetries):
                try:
                    if data.coupon[0]:
                        await self.bot.send_message(self.channel, f"{emoji.Email} *{data.title[:50]}*\
                                                    \n\n{emoji.MoneyBag} {data.oldPrice}€ invece di {data.price}€\
                                                    \n[{emoji.ArrowRight}]({data.image}) {data.affiliateLink}\
                                                    \n\n{emoji.CheckMark} Applica il coupon in pagina di {data.coupon[0]}{data.coupon[1]}\
                                                    \n{emoji.Info} Tutti gli sconti di {self.channel} hanno i prezzi più bassi della media!",
                                                    parse_mode="Markdown")
                    else:
                        await self.bot.send_message(self.channel, f"{emoji.Email} *{data.title[:50]}*\
                                                    \n\n{emoji.MoneyBag} *Prezzo attuale: {data.price}€*\
                                                    \n{emoji.OldPrice} Prezzo precedente: {data.oldPrice}€\
                                                    \n{emoji.Graphic} Stai risparmiando: _{data.discountPercentage}%_\
                                                    \n[{emoji.ArrowRight}]({data.image}) {data.affiliateLink}\
                                                    \n\n{emoji.Info} Tutti gli sconti di {self.channel} hanno i prezzi più bassi della media!",
                                                    parse_mode="Markdown")
                    logging.info("Telegram Feed: SENT")
                    break
                except Exception as e:
                    logging.error("Telegram Feed: ERROR")
                    logging.error(e)
        if self.twitterBot and not self.debug:
            for retry in range(maxRetries):
                try:
                    if data.coupon[0]:
                        self.twitterBot.update_status(f"{emoji.Email} {data.title[:50]}\n\n{emoji.MoneyBag} {data.oldPrice}€ invece di {data.price}€\n{emoji.ArrowRight} {data.affiliateLink}\n\n{emoji.CheckMark} Applica il coupon in pagina di {data.coupon[0]}{data.coupon[1]}\n#offerte {time.strftime('#%d%B')}")
                    else:
                        self.twitterBot.update_status(f"{emoji.Email} {data.title[:50]}\n{emoji.MoneyBag} Prezzo attuale: {data.price}€\n{emoji.OldPrice} Prezzo precedente: {data.oldPrice}€\n{emoji.Graphic} Stai risparmiando: {int(data.discountPercentage)}%\n{emoji.ArrowRight} {data.affiliateLink}\n\n#offerte {time.strftime('#%d%B')}")
                    logging.info("Twitter Feed: SENT")
                    break
                except Exception as e:
                    logging.error("Twitter Feed: ERROR")
                    logging.error(e)
        if self.igBot and not self.debug:
            pass

    async def dealsMaster(self, dope):
        while True:
            await asyncio.sleep(0.0001)

            self.time = float(datetime.now().strftime('%H.%M'))

            while self.debug or self.dealsMasterFlag and self.time >= self.startTime and self.time <= self.stopTime:
                if not self.dealsMasterFlag: break
                self.time = float(datetime.now().strftime('%H.%M'))

                choiceList = [1, 2, 3, 4, 5] # [ebay, amazon, bangood, gearbest, aliexpress]
                choice = random.choice(choiceList)

                choice = 2

                if choice == 1:
                    result = None
                    while not result:
                        readykeyword = random.choice(self.keywords)
                        hunter = ebay.hunter(self.ebayTag, self.bitlyToken, dbName={self.adminID}, keyword=readykeyword, discountOffset=self.discountOffset)
                        result = await hunter.engine()
                        await asyncio.sleep(0.5)
                if choice == 2:
                    result = None
                    while not result:
                        readykeyword = random.choice(self.keywords)
                        hunter = amazon.hunter(self.amazonTag, self.bitlyToken, dbName={self.adminID}, keyword=readykeyword, discountOffset=self.discountOffset)
                        result = await hunter.engine()
                        await asyncio.sleep(0.5)
                if choice == 3:
                    result = None
                    while not result:
                        readykeyword = random.choice(self.keywords)
                        hunter = bangood.hunter(self.bangoodTag, self.bitlyToken, dbName={self.adminID}, keyword=readykeyword, discountOffset=self.discountOffset)
                        result = await hunter.engine()
                        await asyncio.sleep(0.5)
                if choice == 4:
                    result = None
                    while not result:
                        readykeyword = random.choice(self.keywords)
                        hunter = gearbest.hunter(self.gearbestTag, self.bitlyToken, dbName={self.adminID}, keyword=readykeyword, discountOffset=self.discountOffset)
                        result = await hunter.engine()
                        await asyncio.sleep(0.5)
                if choice == 5:
                    result = None
                    while not result:
                        readykeyword = random.choice(self.keywords)
                        hunter = aliexpress.hunter(self.aliExpressTag, self.bitlyToken, dbName={self.adminID}, keyword=readykeyword, discountOffset=self.discountOffset)
                        result = await hunter.engine()
                        await asyncio.sleep(0.5)

                await self.speaker(result)
                await asyncio.sleep(self.delay)

    async def handShifter(self, dope):
        msg = dope.text

        if 'https://' in msg:
            targets = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', msg)

            i=0
            log = []
            log.append(await dope.reply(f"{emoji.Loading} Loading", parse_mode="Markdown"))
            for target in targets:
                i = i+1
                result = None

                await asyncio.sleep(0.0001)

                if self.ebayTag:
                    hunter = ebay.hunter(self.ebayTag, self.bitlyToken, dbName={self.adminID}, target=target)
                    result = await hunter.engine()
                    if result:
                        await self.speaker(result)
                        log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Email} {target}", parse_mode="Markdown"))
                    else:
                        log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Error} {target}", parse_mode="Markdown"))
                if not result:
                    if self.amazonTag:
                        hunter = amazon.hunter(self.amazonTag, self.bitlyToken, dbName={self.adminID}, target=target)
                        result = await hunter.engine()
                        if result:
                            await self.speaker(result)
                            log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Email} {target}", parse_mode="Markdown"))
                        else:
                            log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Error} {target}", parse_mode="Markdown"))
                    if not result:
                        if self.bangoodTag:
                            hunter = bangood.hunter(self.bangoodTag, self.bitlyToken, dbName={self.adminID}, target=target)
                            result = await hunter.engine()
                            if result:
                                await self.speaker(result)
                                log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Email} {target}", parse_mode="Markdown"))
                            else:
                                log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Error} {target}", parse_mode="Markdown"))
                        if not result:
                            if self.gearbestTag:
                                hunter = gearbest.hunter(self.gearbestTag, self.bitlyToken, dbName={self.adminID}, target=target)
                                result = await hunter.engine()
                                if result:
                                    await self.speaker(result)
                                    log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Email} {target}", parse_mode="Markdown"))
                                else:
                                    log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Error} {target}", parse_mode="Markdown"))
                            if not result:
                                if self.aliExpressTag:
                                    hunter = aliexpress.hunter(self.aliExpressTag, self.bitlyToken, dbName={self.adminID}, target=target)
                                    result = await hunter.engine()
                                    if result:
                                        await self.speaker(result)
                                        log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Email} {target}", parse_mode="Markdown"))
                                    else:
                                        log.append(await types.message.Message.edit_text(log[i-1], text=f"{emoji.Error} {target}", parse_mode="Markdown"))

    async def msgGateway(self, dope):
        if self.inputSwitch:
            self.input = dope.text
        else:
            self.input = None

        msg = dope.text
        if 'https://' in msg:
            await self.handShifter(dope)

    async def queryGateway(self, query):
        self.query = query
        callbackData = self.query.data

        if query.from_user.id == self.adminID:
            if callbackData == "main":
                await self.main(query)
            if callbackData == "starter":
                await self.starter(query)
            if callbackData == "startDealsMaster":
                await self.dealsMasterStarter(query)
            if callbackData == "stopDealsMaster":
                await self.dealsMasterKillSwitch(query)
            if callbackData == "settings":
                await self.settings(query)
            if callbackData == "delaySetup":
                await self.delaySetup(query)
            if callbackData == "activtyTimeSetup":
                await self.activtyTimeSetup(query)
            if callbackData =="keywordSetup":
                await self.keywordSetup(query)
            if callbackData =="channelSetup":
                await self.channelSetup(query)
            if callbackData =="discountSetup":
                await self.discountSetup(query)
        else:
            await query.answer(f"{emoji.Error} Access Denied")

    async def main(self, dope):
        self.input = None
        self.inputSwitch = False

        keyboard_markup = types.InlineKeyboardMarkup()

        text_and_data = (
            (f'{emoji.Wrench} Settings', 'settings'),
            (f'{emoji.Asterisk} Starter', 'starter'),
        )

        row_btns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in text_and_data)
        keyboard_markup.row(*row_btns)

        if self.refresh:
            try:
                await self.bot.delete_message(dope.from_user.id, self.refresh['message_id'])
            except Exception:
                pass

        self.refresh = await self.bot.send_message(dope.from_user.id, f"{emoji.Dog} Deals Hunter: Alpha v1\
                                                    \n{emoji.UpTime} Uptime: {self.getUptime()}\
                                                    \n\n{emoji.CheckMark} Deals Master: {self.dealsMasterFlag}\
                                                    \n{emoji.Watch} Range Orario: {self.startTime}, {self.stopTime}",
                                                    reply_markup=keyboard_markup, parse_mode="Markdown")

    async def dealsMasterStarter(self, dope):
        if not self.dealsMasterFlag:
            self.dealsMasterFlag = True
            await dope.answer(f"{emoji.NoProblem} Il Deals Master è stato avviato")
            await self.dealsMaster(dope)
        else:
            await dope.answer(f"{emoji.NoProblem} Il Deals Master è già in esecuzione")

    async def dealsMasterKillSwitch(self, dope):
        if self.dealsMasterFlag:
            self.dealsMasterFlag = False
            await dope.answer(f"{emoji.NoProblem} Il Deals Master è stato arrestato")
        else:
            await dope.answer(f"{emoji.Error} Il Deals Master non è in esecuzione")

    async def starter(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()

        firstRow = (
            (f'{emoji.Asterisk} Start Autposting', 'startDealsMaster'),
            (f'{emoji.Error} Stop Autposting', 'stopDealsMaster'),
        )

        firstRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in firstRow)
        keyboard_markup.row(*firstRowBtns)
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi decidere se eseguire o fermare il Deals Master",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")

    async def settings(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()

        firstRow = (
            (f'{emoji.Watch} Delay', 'delaySetup'),
            (f'{emoji.Watch} Activty Time', 'activtyTimeSetup'),
        )

        firstRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in firstRow)
        keyboard_markup.row(*firstRowBtns)

        secondRow = (
            (f'{emoji.Bolt} Channel', 'channelSetup'),
            (f'{emoji.Bolt} Keywords', 'keywordSetup'),
            (f'{emoji.Bolt} Discount', 'discountSetup'),
        )

        secondRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in secondRow)
        keyboard_markup.row(*secondRowBtns)
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare il bot secondo le tue esigenze",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")

    async def delaySetup(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare la latenza fra le offerte inviate dal bot.\
                                                                \n{emoji.Asterisk} Attuale: {self.delay}s\
                                                                \n\nInviami la letenza che ci deve essere fra le offerte espressa in secondi.\
                                                                \nEx: 1800",
                                                                reply_markup=keyboard_markup,  parse_mode="Markdown")

        self.inputSwitch = True
        self.input = None

        while True:
            await asyncio.sleep(0.0001)
            if type(self.input) is str:
                try:
                    self.input = int(self.input)
                except:
                    self.input = None

                if self.input and self.input >= 600 and self.input <= 10800:
                    await self.settingsLoader('delay', self.input)
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.NoProblem} *Delay impostato*",
                                                        reply_markup=keyboard_markup,  parse_mode="Markdown")
                    self.inputSwitch = False
                    self.input = None
                    break
                else:
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                                                                \n\n1. Il valore deve stare fra 600 e 10800 secondi.\
                                                                \n2. Il valore deve essere di tipo intero.",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")
                    self.input = None

    async def activtyTimeSetup(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare l'intervallo\
                                                                di tempo giornaliero in cui il bot potrà postare le offerte.\
                                                                \n{emoji.Asterisk} Attuale: {self.startTime}, {self.stopTime}\
                                                                \n\nInvia l'orario d'inizio e l'orario di fine seperato da virgola.\
                                                                \nEx: 7.00, 22.00",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")

        self.inputSwitch = True
        self.input = None

        while True:
            await asyncio.sleep(0.0001)
            if type(self.input) is str:
                try:
                    data = self.input.split(',')
                    startTime = float(data[0])
                    stopTime = float(data[1])
                except Exception:
                    startTime = None
                    stopTime = None

                if startTime and stopTime and startTime <= 23.00 and stopTime <= 23.00 and ',' in self.input:
                    await self.settingsLoader('startTime', startTime)
                    await self.settingsLoader('stopTime', stopTime)
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.NoProblem} *Activty Time impostato*",
                                                                reply_markup=keyboard_markup,  parse_mode="Markdown")
                    self.inputSwitch = False
                    self.input = None
                    break
                else:
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                                                                \n\nOrario di inzio esecuzione e orario di fine esecuzione devono essere separati da virgola.\
                                                                \nEx: Il bot inizierà a postare dalle 7.00 alle 22.00 se mi risponderai con (7.00, 22.00)",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")
                    self.input = None

    async def channelSetup(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare i tuoi canali di condivisione Telegram\
                                                                \n{emoji.Asterisk} Attuale: {self.channel}\
                                                                \n\n1. Aggiumgimi come admin e dammi tutti i permessi tranne la possibilità di aggiungere altri admin, nel canale che desideri.\
                                                                \n2. Invia il nome dei tuoi canali Telegram separati da virgola.\
                                                                \nEx: @mychannel", reply_markup=keyboard_markup, parse_mode="Markdown")

        self.inputSwitch = True
        self.input = None

        while True:
            await asyncio.sleep(0.0001)
            if type(self.input) is str and self.input.startswith('@'):
                try:
                    test = await self.bot.send_message(self.input, f"{emoji.CheckMark}")
                    await self.bot.delete_message(self.input, test['message_id'])

                    await self.settingsLoader('channel', self.input)
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.NoProblem} *Channels impostato*",
                                                                reply_markup=keyboard_markup,  parse_mode="Markdown")
                    self.inputSwitch = False
                    self.input = None
                    break
                except:
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.Error} Ricordati di aggiungermi al canale come Admin!",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")
                    self.input = None

    async def keywordSetup(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare le Keywords di ricerca\
                                                                \n\nInvia le keywords di ricerca desiderate separate da virgola.\
                                                                \n\n{emoji.Asterisk} *Keywords Attuali:*\n`{','.join([str(elem).strip() for elem in self.keywords])}`",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")

        self.inputSwitch = True
        self.input = None

        while True:
            await asyncio.sleep(0.0001)
            if type(self.input) is str:
                if ',' in self.input:
                    data = self.input.split(',')
                    data = [clearData.strip() for clearData in data]

                    await self.settingsLoader('keywords', data)
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.NoProblem} *Keywords impostate*", reply_markup=keyboard_markup,  parse_mode="Markdown")
                    self.inputSwitch = False
                    self.input = None
                    break
                else:
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                                                                \n\nLe Keywords devono essere separate da virgola.\
                                                                \n\nEx: Il bot inizierà a postare offerte riguardanti mouse e tastiere se mi risponderai con (mouse, tastiere)",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")
                    self.input = None

    async def discountSetup(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare la percentuale di sconto minima che desideri\
                                                                \n{emoji.Asterisk} Attuale: {self.discountOffset}\
                                                                \n\nInvia la percentuale di sconto desiderata.",
                                                                reply_markup=keyboard_markup, parse_mode="Markdown")

        self.inputSwitch = True
        self.input = None

        while True:
            await asyncio.sleep(0.0001)
            if type(self.input) is str:
                try:
                    self.input = float(self.input.replace('%',''))
                except:
                    self.input = None

                if type(self.input) is float:
                    await self.settingsLoader('discountOffset', self.input)
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.NoProblem} Discount offset impostato",
                                                                reply_markup=keyboard_markup,  parse_mode="Markdown")
                    self.inputSwitch = False
                    self.input = None
                    break
                else:
                    self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*", reply_markup=keyboard_markup, parse_mode="Markdown")
                    self.refresh = None

if __name__ == '__main__':
    debug = False
    if debug:
        token = "YOUR_TELEGRAM_BOT_TOKEN"
    else:
        token = "YOUR_TELEGRAM_BOT_TOKEN"

    asyncio.run(diffuser(debug=debug, telegramBotToken=token, adminID=123456789))
