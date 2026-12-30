######## LIBS ########
import time
import json
import emoji
import random
import tweepy
import logging
import asyncio
import threading
from datetime import datetime
from instapy_cli import client
from aiogram import Bot, Dispatcher, executor, types
######## LIBS ########

######## offersHounds ########
from Modules.amazonHound import hound as amazonHound
from Modules.gearbestHound import hound as gearbestHound
from Modules.ebayHound import hound as ebayHound
######## offersHounds ########

class emoji:
    Email = emoji.emojize(":envelope_with_arrow:", use_aliases=True)
    MoneyBag = emoji.emojize(":moneybag:", use_aliases=True)
    OldPrice = emoji.emojize(":x:", use_aliases=True)
    Graphic = emoji.emojize(":chart_with_downwards_trend:", use_aliases=True)
    ArrowRight = emoji.emojize(":arrow_right:", use_aliases=True)
    Error = emoji.emojize(":red_circle:", use_aliases=True)
    NoProblem = emoji.emojize(":white_circle:", use_aliases=True)

def settingsLoader():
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
        amazonLinks = configData['popularizer'][0]['amazonLinks']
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

        ######## Instagram ########
        igUsername = configData['popularizer'][0]['igUsername']
        igPassword = configData['popularizer'][0]['igPassword']
        ######## Instagram ########

    return(DEBUG, telegramBotToken, adminAuthorizedId, delay, channel, amazonLinks,
            acceptedDiscount, startTime, stopTime, twitterAPIkey, twitterAPIsecretkey,
                twitterAccessToken, twitterAccesstokensecret, igUsername, igPassword, gearbestLinks, ebayLinks)

def timeUpdater(): # timeUpdater Thread
    logging.info("timeUpdater() - [STARTED]")
    while True:
        global timeNow
        timeNow = float(datetime.now().strftime('%H.%M'))
        time.sleep(10)

######################## INIT ########################
######################## INIT ########################
#....................................................#
#....................................................#

######## TIME ########
timeNow = None
######## TIME ########
######## Logging Config ########
FORMAT = ('[%(asctime)s] - %(levelname)s : %(message)s')
logging.basicConfig(format=FORMAT, level=logging.INFO)
######## Logging Config ########
# settingsLoader() Call
(DEBUG, telegramBotToken, adminAuthorizedId, delay, channel, amazonLinks,
 acceptedDiscount, startTime, stopTime, twitterAPIkey, twitterAPIsecretkey,
  twitterAccessToken, twitterAccesstokensecret, igUsername, igPassword, gearbestLinks, ebayLinks) = settingsLoader()

offersLoopFlag = False
######## TelegramBot Setup ########
bot = Bot(token=telegramBotToken)
dp = Dispatcher(bot)
######## TelegramBot Setup ########

######## Twitter Setup ########
auth = tweepy.OAuthHandler(twitterAPIkey, twitterAPIsecretkey)
auth.set_access_token(twitterAccessToken, twitterAccesstokensecret)
twitterBot = tweepy.API(auth)
######## Twitter Setup ########

######## Instagram Setup ########
cli=client(igUsername, igPassword)
######## Instagram Setup ########
#....................................................#
#....................................................#
######################## INIT ########################
######################## INIT ########################

async def offersLoop(message):
    await message.reply(f"{emoji.NoProblem} Il bot è stato avviato")
    logging.info("OffersLoop was started")

    ######## VARS ########
    global offersLoopFlag
    offersLoopFlag = True
    counter = 0 #links index
    maxRetry = 5 #max retry for sending a Feed
    ######## VARS ########

################### PURE POPULARIZER ###################
################### PURE POPULARIZER ###################
    while True:
        if (timeNow >= startTime and timeNow <= stopTime and offersLoopFlag == True): # it's time to start?
            logging.info("Time and OffersLoopFlag it's OK! I'm into the main Loop")
            choiceList = [1,2,2,2,3]
            houndChoice = random.choice(choiceList)

            if houndChoice == 1:
                while True:
                    link = random.choice(gearbestLinks)
                    try:
                        popuHound = await gearbestHound.engine(link, acceptedDiscount)
                        popuHound.title
                        break
                    except AttributeError:
                        pass
            if houndChoice == 2:
                while True:
                    link = random.choice(amazonLinks)
                    try:
                        popuHound = await amazonHound.engine(link, acceptedDiscount)
                        popuHound.title
                        break
                    except AttributeError:
                        pass
            if houndChoice == 3:
                while True:
                    link = random.choice(ebayLinks)
                    try:
                        popuHound = await ebayHound.engine(link, acceptedDiscount)
                        popuHound.title
                        break
                    except AttributeError:
                        pass

############ FEED ############
############ FEED ############
            retry = 0
            for retry in range(retry, maxRetry):
                try:
                    # telegram message
                    logging.info("Processing Telegram Feed")
                    await bot.send_message(channel, f"{emoji.Email} *{popuHound.title[:50]}*\n\n{emoji.MoneyBag} *Prezzo attuale: {popuHound.price}€*\n{emoji.OldPrice} Prezzo precedente: {popuHound.oldPrice}€\n{emoji.Graphic} Stai risparmiando: _{int(popuHound.discount)}€_\n[{emoji.ArrowRight}]({popuHound.image}) {popuHound.affiliateLink}", parse_mode="Markdown")
                    await bot.send_message(message.chat.id, f"{emoji.Email} Telegram Feed: SENT")
                    logging.info("Telegram Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Telegram Feed: ERROR")
                    await bot.send_message(message.chat.id, f"{emoji.Error} Telegram Feed: ERROR")
                    await bot.send_message(message.chat.id, f"#####CONSOLE#####\n`{e}`\n#####CONSOLE#####", parse_mode="Markdown")
                    await bot.send_message(message.chat.id, f"{emoji.Error} Riprovo[{retry}]")
            retry = 0
            for retry in range(retry, maxRetry):
                try:
                    # twitter message
                    logging.info("Processing Twitter Feed")
                    twitterBot.update_status(f"{emoji.Email} {popuHound.title[:50]}\n{emoji.MoneyBag} Prezzo attuale: {popuHound.price}€\n{emoji.OldPrice} Prezzo precedente: {popuHound.oldPrice}€\n{emoji.Graphic} Stai risparmiando: {int(popuHound.discount)}€\n{emoji.ArrowRight} {popuHound.affiliateLink}\n\n#offerte")
                    await bot.send_message(message.chat.id, f"{emoji.Email} Twitter Feed: SENT")
                    logging.info("Twitter Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Twitter Feed: ERROR")
                    await bot.send_message(message.chat.id, f"{emoji.Error} Twitter Feed: ERROR")
                    await bot.send_message(message.chat.id, f"#####CONSOLE#####\n`{e}`\n#####CONSOLE#####", parse_mode="Markdown")
                    await bot.send_message(message.chat.id, f"{emoji.Error} Riprovo[{retry}]")
            retry = 0
            for retry in range(retry, maxRetry):
                try:
                    # Instagram post
                    logging.info("Processing Instagram Feed")
                    cli.upload(popuHound.image, f"{emoji.Email} {popuHound.title[:20]}\n{emoji.MoneyBag} Prezzo attuale: {popuHound.price}€\n{emoji.OldPrice} Prezzo precedente: {popuHound.oldPrice}€\n{emoji.Graphic} Stai risparmiando: {int(popuHound.discount)}€\n{emoji.ArrowRight} {popuHound.affiliateLink}\n{emoji.ArrowRight} TUTTI I LINK IN BIO!\n{emoji.ArrowRight} ENTRARE NEL CANLE TELGRAM!\n\n#offerte")
                    await bot.send_message(message.chat.id, f"{emoji.Email} Instagram Feed: SENT")
                    logging.info("Instagram Feed: SENT")
                    break
                except Exception as e:
                    logging.info("Instagram Feed: ERROR")
                    await bot.send_message(message.chat.id, f"{emoji.Error} Instagram Feed: ERROR")
                    await bot.send_message(message.chat.id, f"#####CONSOLE#####\n`{e}`\n#####CONSOLE#####", parse_mode="Markdown")
                    await bot.send_message(message.chat.id, f"{emoji.Error} Riprovo[{retry}]")


            counter = counter+1
            logging.info(f"I'm wasting time [{delay}]")
            await asyncio.sleep(delay) # This task will be suspended by delay, but other task are runnable
        await asyncio.sleep(0.00001) # Suspending this task while it's not time to start the offersLoop
############ FEED ############
############ FEED ############

################### PURE POPULARIZER ###################
################### PURE POPULARIZER ###################

######################## TelegramBotCommands ########################
######################## TelegramBotCommands ########################
@dp.message_handler(commands=['start'])
async def offersLoopStarter(message: types.Message):
    if offersLoopFlag == False:
        await offersLoop(message)
    else:
        await message.reply(f"{emoji.Error} Il bot è già in esecuzione")

@dp.message_handler(commands=['stop'])
async def offersLoopKillSwitch(message: types.Message):
    global offersLoopFlag
    if offersLoopFlag is not True:
        await message.reply(f"{emoji.Error} Il bot non è ancora stato eseguito")
    else:
        logging.info("The OffersLoop was killed")
        await message.reply(f"{emoji.NoProblem} Il bot è stato fermato")
        offersLoopFlag = False
######################## TelegramBotCommands ########################
######################## TelegramBotCommands ########################

if __name__ == "__main__":
    timeThread = threading.Thread(target = timeUpdater).start()
    executor.start_polling(dp, skip_updates=True)
else:
    logging.info("I'm not a Module")
