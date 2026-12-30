import os
import time
import json
import emoji
import random
import tweepy
import logging
import asyncio
import threading
from datetime import datetime
from aiogram import Bot, Dispatcher, executor, types, exceptions

######## offersHounds ########
import Modules.amazon as amazon
# from Modules.gearbestHound import hound as gearbestHound
# from Modules.ebayHound import hound as ebayHound
######## offersHounds ########

class emoji:
    Email = emoji.emojize(":envelope_with_arrow:", use_aliases=True)
    MoneyBag = emoji.emojize(":moneybag:", use_aliases=True)
    OldPrice = emoji.emojize(":x:", use_aliases=True)
    Graphic = emoji.emojize(":chart_with_downwards_trend:", use_aliases=True)
    ArrowRight = emoji.emojize(":arrow_right:", use_aliases=True)
    Error = emoji.emojize(":red_circle:", use_aliases=True)
    NoProblem = emoji.emojize(":white_circle:", use_aliases=True)
    Boom  = emoji.emojize(":boom:", use_aliases=True)
    Asterisk = emoji.emojize(":eight_spoked_asterisk:", use_aliases=True)
    CheckMark = emoji.emojize(":white_check_mark:", use_aliases=True)
    Smiley = emoji.emojize(":smiley:", use_aliases=True)
    Wrench = emoji.emojize(":wrench:" , use_aliases=True)
    Home = emoji.emojize(":house:", use_aliases=True)
    Watch = emoji.emojize(":watch:", use_aliases=True)
    Bolt = emoji.emojize(":nut_and_bolt:", use_aliases=True)
    Info = emoji.emojize(":information_source:️", use_aliases=True)

def settingsLoader(): # settingsLoader Thread
    logging.info("settingsLoader() - [STARTED]")

    global DEBUG, telegramBotToken, adminAuthorizedId, delay, channel, keyword,\
            acceptedDiscount, startTime, stopTime, twitterAPIkey, twitterAPIsecretkey,\
            twitterAccessToken, twitterAccesstokensecret, gearbestLinks, ebayLinks,\
            affiliateTag, bitlyToken

    while True:
        with open('settings/config.json', 'r') as f:
            configData = json.load(f)

        ######## TelegramBot ########
        channel = configData['popularizer'][0]['channel']
        # Setting up the DEBUG mode
        if configData['popularizer'][0]['DEBUG'] == "True":
            DEBUG = True
            channel = configData['popularizer'][0]['debugChannel']
        else:
            DEBUG = False

        telegramBotToken = configData['popularizer'][0]['telegramBotToken']
        adminAuthorizedId = configData['popularizer'][0]['adminAuthorizedId']
        delay = int(configData['popularizer'][0]['delay'])
        startTime = float(configData['popularizer'][0]['startTime'])
        stopTime = float(configData['popularizer'][0]['stopTime'])
        ######## TelegramBot ########

        acceptedDiscount = float(configData['popularizer'][0]['acceptedDiscount'])
        ######## Hounds ########
        keyword = configData['popularizer'][0]['keyword']
        affiliateTag = configData['popularizer'][0]['affiliateTag']
        bitlyToken = configData['popularizer'][0]['bitlyToken']

        ######## GearBestHound ########
        gearbestLinks = configData['popularizer'][0]['gearbestLinks']
        ######## ebayHound ########
        ebayLinks = configData['popularizer'][0]['RSSebayLinks']
        ######## Hounds ########

        ######## Twitter ########
        twitterAPIkey = configData['popularizer'][0]['twitterAPIkey']
        twitterAPIsecretkey = configData['popularizer'][0]['twitterAPIsecretkey']
        twitterAccessToken = configData['popularizer'][0]['twitterAccessToken']
        twitterAccesstokensecret = configData['popularizer'][0]['twitterAccesstokensecret']
        ######## Twitter ########

        ######## Delay ########
        time.sleep(1)
        ######## Delay ########

def settingsUpdater(target, input):
    with open('settings/config.json', 'r+') as f:
        data = json.load(f)
        data['popularizer'][0][target] = input
        f.seek(0)
        json.dump(data, f, indent=4)
        f.truncate()

def checkList():
    while True:
        hostname = "1.1.1.1"
        response = os.system("ping -c 1 " + hostname)

        if response == 0:
          logging.info("NETWORK - [ONLINE]")
          break
        else:
          logging.info("NETWORK - [OFFLINE]")
          time.sleep(1)
    return

######################################################
######################## INIT ########################
#....................................................#

######## Logging Config ########
FORMAT = ('[%(asctime)s] - %(levelname)s : %(message)s')
logging.basicConfig(format=FORMAT, level=logging.INFO)
######## Logging Config ########

######## settingsLoader() Call ########
offersLoopFlag = False
settingsThread = threading.Thread(target = settingsLoader).start()
refresh = None
inputKillSwitch = None
time.sleep(0.01)
######## settingsLoader() Call ########

######## TelegramBot Setup ########
bot = Bot(token=telegramBotToken)
dp = Dispatcher(bot)
######## TelegramBot Setup ########

######## Twitter Setup ########
auth = tweepy.OAuthHandler(twitterAPIkey, twitterAPIsecretkey)
auth.set_access_token(twitterAccessToken, twitterAccesstokensecret)
twitterBot = tweepy.API(auth)
######## Twitter Setup ########

#....................................................#
######################## INIT ########################
######################################################

async def offersLoop(query):
    await query.answer(f"{emoji.NoProblem} AUTOPOSTING: ON")
    logging.info("OffersLoop was started")

    ######## VARS ########
    maxRetry = 5 #max retries for sending a Feed
    ######## VARS ########

    ################### PURE POPULARIZER ###################
    ################### PURE POPULARIZER ###################
    while True:
        noTime = None
        timeNow = float(datetime.now().strftime('%H.%M'))
        if (offersLoopFlag and timeNow >= startTime and timeNow <= stopTime or DEBUG and offersLoopFlag or noTime and offersLoopFlag): # it's time to start?
            logging.info("Time and OffersLoopFlag it's OK! I'm into the main Loop")
            # choiceList = [2, 2, 2]
            # houndChoice = random.choice(choiceList)
            houndChoice = 2

            if houndChoice == 2:
                amazonResult = None
                while not amazonResult:
                    readykeyword = random.choice(keyword)
                    amazonHunter = amazon.hunter(affiliateTag, bitlyToken, keyword=readykeyword, discountOffset=acceptedDiscount)
                    amazonResult = await amazonHunter.engine()

            ##############################
            ############ FEED ############
            retry = 0
            for retry in range(retry, maxRetry):
                try:
                    # telegram message
                    logging.info("Processing Telegram Feed")
                    await bot.send_message(channel, f"{emoji.Email} *{amazonResult.title[:50]}*\n\n{emoji.MoneyBag} *Prezzo attuale: {amazonResult.price}€*\n{emoji.OldPrice} Prezzo precedente: {amazonResult.oldPrice}€\n{emoji.Graphic} Stai risparmiando: _{int(amazonResult.discountPercentage)}%_\n[{emoji.ArrowRight}]({amazonResult.image}) {amazonResult.affiliateLink}\n\n{emoji.Info} Tutti gli sconti di @offertenonstop hanno i prezzi più bassi della media!", parse_mode="Markdown")
                    logging.info("Telegram Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Telegram Feed: ERROR")
                    logging.info(e)
            retry = 0
            for retry in range(retry, maxRetry):
                try:
                    # twitter message
                    logging.info("Processing Twitter Feed")
                    twitterBot.update_status(f"{emoji.Email} {amazonResult.title[:50]}\n{emoji.MoneyBag} Prezzo attuale: {amazonResult.price}€\n{emoji.OldPrice} Prezzo precedente: {amazonResult.oldPrice}€\n{emoji.Graphic} Stai risparmiando: {int(amazonResult.discountPercentage)}%\n{emoji.ArrowRight} {amazonResult.affiliateLink}\n\n{emoji.Info} Tutti gli sconti di @offertenonstop hanno i prezzi più bassi della media!\n#offerte")
                    logging.info("Twitter Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Twitter Feed: ERROR")
                    logging.info(e)
            ############ FEED ############
            ##############################

            logging.info(f"I'm wasting time [{delay}]")
            await asyncio.sleep(delay) # This task will be suspended by delay, but other task are runnable
        await asyncio.sleep(1) # Suspending this task while it's not time to start the offersLoop

    ################### PURE POPULARIZER ###################
    ################### PURE POPULARIZER ###################

##########################################################
#################### TelegramBotStuff ####################
#........................................................#

@dp.callback_query_handler(text='startOffersLoop')
async def offersLoopStarter(query):
    if(query.from_user.id == int(adminAuthorizedId)):
        global offersLoopFlag
        if offersLoopFlag == False:
            offersLoopFlag = True
            await offersLoop(query)
        else:
            await query.answer(f"{emoji.Error} Il bot è già in esecuzione")
    else:
        await query.answer(f"{emoji.Error} Accesso Negato")

@dp.callback_query_handler(text='stopOffersLoop')
async def offersLoopKillSwitch(query):
    if(query.from_user.id == int(adminAuthorizedId)):
        global offersLoopFlag
        if offersLoopFlag is not True:
            await query.answer(f"{emoji.Error} Il bot non è ancora stato eseguito")
        else:
            offersLoopFlag = False
            logging.info("The OffersLoop was killed")
            await query.answer(f"{emoji.Error} AUTOPOSTING: OFF")
    else:
        await query.answer(f"{emoji.Error} Accesso Negato")

@dp.callback_query_handler(text='delaySetup')
async def delaySetup(query):
    global refresh
    keyboard_markup = types.InlineKeyboardMarkup()
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} *delaySetup*", reply_markup=keyboard_markup,  parse_mode="Markdown")

    global input
    global inputKillSwitch
    inputKillSwitch = False

    while True:
        if type(input) is str:
            try:
                input = int(input)
            except:
                input = None

            if type(input) is int and input >= 1 and input <= 10800:
                settingsUpdater('delay', input)
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.NoProblem} *Ottimo!*", reply_markup=keyboard_markup,  parse_mode="Markdown")
                inputKillSwitch = True
                input = None
                break
            else:
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                \n\n1. Il valore deve stare fra 1 e 10800 secondi\
                \n2. Il valore deve essere di tipo intero", reply_markup=keyboard_markup, parse_mode="Markdown")
                input = None

        await asyncio.sleep(0.1)

@dp.callback_query_handler(text='activtyTimeSetup')
async def activtyTimeSetup(query):
    global refresh
    keyboard_markup = types.InlineKeyboardMarkup()
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} *activtyTimeSetup*", reply_markup=keyboard_markup, parse_mode="Markdown")

    global input
    global inputKillSwitch
    inputKillSwitch = False

    while True:
        if type(input) is str:
            data = input.split(',')
            try:
                startTime = float(data[0])
                stopTime = float(data[1])
            except Exception:
                startTime = None
                stopTime = None

            if type(startTime) is float and type(stopTime) is float and ',' in input:
                settingsUpdater('startTime', startTime)
                settingsUpdater('stopTime', stopTime)
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.NoProblem} *Ottimo!*", reply_markup=keyboard_markup,  parse_mode="Markdown")
                inputKillSwitch = True
                input = None
                break
            else:
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                \n\nOrario di inzio esecuzione e orario di fine esecuzione devono essere separati da virgola.\
                \nE.g: Il bot inizierà a postare dalle 7.00 alle 22.00 se mi risponderai con (7.00, 22.00)", reply_markup=keyboard_markup, parse_mode="Markdown")
                input = None

        await asyncio.sleep(0.1)

@dp.callback_query_handler(text='channelSetup')
async def channelSetup(query):
    global refresh
    keyboard_markup = types.InlineKeyboardMarkup()
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} *channelSetup*", reply_markup=keyboard_markup, parse_mode="Markdown")

    global input
    global inputKillSwitch
    inputKillSwitch = False

    while True:
        if type(input) is str and input[0] == "@":
            try:
                refresh = await bot.send_message(input, f"{emoji.CheckMark}")
                await bot.delete_message(input, refresh['message_id'])

                settingsUpdater('channel', input)
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.NoProblem} *Ottimo!*", reply_markup=keyboard_markup,  parse_mode="Markdown")
                inputKillSwitch = True
                input = None
                break
            except:
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.Error} Ricordati di aggiungermi al canale come Admin!", reply_markup=keyboard_markup, parse_mode="Markdown")
                input = None

        await asyncio.sleep(0.1)


@dp.callback_query_handler(text='keywordSetup')
async def keywordSetup(query):
    global refresh
    keyboard_markup = types.InlineKeyboardMarkup()
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} *keywordSetup*\nInvia le keywords di ricerca desiderate separate da virgola.\n\n{emoji.NoProblem} *Keywords Attuali:*\n`{','.join([str(elem).strip() for elem in keyword])}`", reply_markup=keyboard_markup, parse_mode="Markdown")

    global input
    global inputKillSwitch
    inputKillSwitch = False

    while True:
        if type(input) is str:
            if ',' in input:
                data = input.split(',')
                data = [clearData.strip() for clearData in data]

                settingsUpdater('keyword', data)
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.NoProblem} *Ottimo!*", reply_markup=keyboard_markup,  parse_mode="Markdown")
                inputKillSwitch = True
                input = None
                break
            else:
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                \n\nLe Keyword devono essere separate da virgola.\
                \n\nE.g: Il bot inizierà a postare offerte riguardanti mouse e tastiere se mi risponderai con (mouse, tastiere)", reply_markup=keyboard_markup, parse_mode="Markdown")
                input = None

        await asyncio.sleep(0.1)

@dp.callback_query_handler(text='discountSetup')
async def discountSetup(query):
    global refresh
    keyboard_markup = types.InlineKeyboardMarkup()
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} *discountSetup*", reply_markup=keyboard_markup, parse_mode="Markdown")

    global input
    global inputKillSwitch
    inputKillSwitch = False

    while True:
        if type(input) is str:
            try:
                input = float(input)
            except:
                input = None

            if type(input) is float:
                settingsUpdater('acceptedDiscount', input)
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.NoProblem} *Ottimo!*", reply_markup=keyboard_markup,  parse_mode="Markdown")
                inputKillSwitch = True
                input = None
                break
            else:
                refresh = await bot.send_message(query.from_user.id, text=f"{emoji.Error} *Il valore non rispetta le linee guida*\
                \n\nIl valore deve essere un numero", reply_markup=keyboard_markup, parse_mode="Markdown")
                input = None

        await asyncio.sleep(0.1)


######################################################################
######################################################################

refresh =  None

def homeButtons():
    keyboard_markup = types.InlineKeyboardMarkup()

    home = (
        (f'{emoji.Home} Home', 'main'),
    )
    homeRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in home)

    return homeRowBtns

@dp.message_handler(commands=['start','menu'])
@dp.callback_query_handler(text='main')
async def main(query: types.CallbackQuery):
    if(query.from_user.id == int(adminAuthorizedId)):
        global refresh
        global inputKillSwitch
        global input
        input = None
        inputKillSwitch = True

        keyboard_markup = types.InlineKeyboardMarkup()

        text_and_data = (
            (f'{emoji.Wrench} Settings', 'settings'),
            (f'{emoji.Asterisk} Starter', 'starter'),
        )

        row_btns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in text_and_data)

        keyboard_markup.row(*row_btns)

        if refresh is not None:
            try:
                await bot.delete_message(query.from_user.id, refresh['message_id'])
            except Exception:
                pass

        refresh = await bot.send_message(query.from_user.id, f"Ciao {query.from_user.first_name} {emoji.Smiley}\nCome Desideri continuare?\n\n_Bot sviluppato da_ @alessiomeloni", reply_markup=keyboard_markup, parse_mode="Markdown")
    else:
        await query.answer(f"{emoji.Error} Accesso Negato")

@dp.callback_query_handler(text='settings')
async def settings(query: types.CallbackQuery):
    global refresh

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
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} In questa sezione puoi impostare il bot a tuo piacimento", reply_markup=keyboard_markup, parse_mode="Markdown")

@dp.callback_query_handler(text='starter')
async def starter(query: types.CallbackQuery):
    global refresh

    keyboard_markup = types.InlineKeyboardMarkup()

    firstRow = (
        (f'{emoji.Asterisk} Start Autposting', 'startOffersLoop'),
        (f'{emoji.Error} Stop Autposting', 'stopOffersLoop'),
    )

    firstRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in firstRow)
    keyboard_markup.row(*firstRowBtns)
    keyboard_markup.row(*homeButtons())

    refresh = await types.message.Message.edit_text(refresh, text=f"{emoji.NoProblem} In questa sezione puoi decidere se eseguire o fermare il bot", reply_markup=keyboard_markup, parse_mode="Markdown")

@dp.message_handler()
async def msgGateway(message: types.Message):
    global input
    global inputKillSwitch
    if inputKillSwitch == False:
        input = message.text
    else:
        input = None

    if message.text.startswith('https://'):
        amazonPhysicalHunter = amazon.hunter(affiliateTag, bitlyToken, target=message.text)
        amazonResult = await amazonPhysicalHunter.engine()

        await message.reply(f"{emoji.NoProblem} Sto caricando l'offerta", parse_mode="Markdown")

        if amazonResult:
            maxRetry = 4
            for retry in range(maxRetry):
                try:
                    # telegram message
                    logging.info("Processing Telegram Feed")
                    await bot.send_message(channel, f"{emoji.Email} *{amazonResult.title[:50]}*\n\n{emoji.MoneyBag} *Prezzo attuale: {amazonResult.price}€*\n{emoji.OldPrice} Prezzo precedente: {amazonResult.oldPrice}€\n{emoji.Graphic} Stai risparmiando: _{int(amazonResult.discountPercentage)}%_\n[{emoji.ArrowRight}]({amazonResult.image}) {amazonResult.affiliateLink}\n\n{emoji.Info} Tutti gli sconti di @offertenonstop hanno i prezzi più bassi della media!", parse_mode="Markdown")
                    logging.info("Telegram Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Telegram Feed: ERROR")
                    logging.info(e)

            for retry in range(maxRetry):
                try:
                    # twitter message
                    logging.info("Processing Twitter Feed")
                    twitterBot.update_status(f"{emoji.Email} {amazonResult.title[:50]}\n{emoji.MoneyBag} Prezzo attuale: {amazonResult.price}€\n{emoji.OldPrice} Prezzo precedente: {amazonResult.oldPrice}€\n{emoji.Graphic} Stai risparmiando: {int(amazonResult.discountPercentage)}%\n{emoji.ArrowRight} {amazonResult.affiliateLink}\n\n{emoji.Info} Tutti gli sconti di @offertenonstop hanno i prezzi più bassi della media!\n#offerte #PrimeDay")
                    logging.info("Twitter Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Twitter Feed: ERROR")
                    logging.info(e)

            await message.reply(f"{emoji.NoProblem} Offerta Pubblicata", parse_mode="Markdown")
        else:
            await message.reply(f"{emoji.Error} Offerta non Riconosciuta", parse_mode="Markdown")

#.........................................................#
#################### TelegramBotStuff ####################
##########################################################

if __name__ == "__main__":
    # checkList()
    executor.start_polling(dp, timeout=300, skip_updates=True)
else:
    logging.info("I'm not a Module")
