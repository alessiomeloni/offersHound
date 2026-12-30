import emoji
import logging
import asyncio
from diffuser import diffuser
from datetime import datetime
from aiogram import Bot, Dispatcher, executor, types, exceptions

######## Logging Config ########
FORMAT = ('[%(asctime)s] - %(levelname)s : %(message)s')
logging.basicConfig(format=FORMAT, level=logging.INFO)
######## Logging Config ########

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
    Dog = emoji.emojize(":dog2:", use_aliases=True)
    MoneyWings = emoji.emojize(":money_with_wings:", use_aliases=True)

    First = emoji.emojize(":one:", use_aliases=True)
    Second = emoji.emojize(":two:", use_aliases=True)
    Third = emoji.emojize(":three:", use_aliases=True)

class botMaster():
    query = None
    time = None
    input = None
    inputSwitch = None
    refresh = None

    def __init__(self, debug, telegramBotToken, adminID):

        ######## Telegram bot Setup ########
        self.telegramBotToken = telegramBotToken
        self.bot = Bot(token=self.telegramBotToken)
        self.dp = Dispatcher(self.bot)

        ######## Handlers ########
        self.dp.register_message_handler(self.main, lambda message: message.text.lower(), commands=['start','menu'])

        self.dp.register_message_handler(self.msgGateway, lambda msg: msg.text.lower())
        self.dp.register_callback_query_handler(self.queryGateway, lambda callback_query: True)
        ######## Handlers ########

        ######## Start that Shit ########
        executor.start_polling(self.dp, timeout=300, skip_updates=True)
        ######## Start that Shit ########

        ######## Telegram bot Setup ########

    def checkList(self):
        while True:
            hostname = "1.1.1.1"
            response = os.system("ping -c 1 " + hostname)

            if response == 0:
              logging.info("NETWORK:\t[ONLINE]")
              break
            else:
              logging.warning("NETWORK:\t[OFFLINE]")
              time.sleep(1)
        return

    def homeButtons(self):
        keyboard_markup = types.InlineKeyboardMarkup()

        home = (
            (f'{emoji.Home} Home', 'main'),
        )
        homeRowBtns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in home)

        return homeRowBtns

    async def msgGateway(self, dope):
        if self.inputSwitch:
            self.input = dope.text
        else:
            self.input = None

    async def queryGateway(self, query):
        self.query = query
        callbackData = self.query.data

        if callbackData == "main":
            await self.main(query)
        if callbackData == "freePlan":
            await self.freePlan(query)
        if callbackData == "pricedPlan":
            await self.pricedPlan(query)

    async def main(self, dope):
        self.input = None
        self.inputSwitch = False

        keyboard_markup = types.InlineKeyboardMarkup()

        text_and_data = (
            (f'{emoji.MoneyWings} Piano Gratuito', 'freePlan'),
            (f'{emoji.MoneyBag} Piano a pagamento', 'pricedPlan'),
        )

        row_btns = (types.InlineKeyboardButton(text, callback_data=data) for text, data in text_and_data)
        keyboard_markup.row(*row_btns)

        if self.refresh:
            try:
                await self.bot.delete_message(dope.from_user.id, self.refresh['message_id'])
            except Exception:
                pass

        self.refresh = await self.bot.send_message(dope.from_user.id, f"{emoji.Smiley} Ciao {dope.from_user.first_name}\
                                                    \n{emoji.Dog} Con questo bot avrai la possibilità di richiedere il tuo Deals Hunter personale.\
                                                    \n\n{emoji.MoneyWings} *Piano Gratuito:* Saranno disponibili tutte le funzionalità del bot ma le offerte non avranno il tuo link affiliato.\
                                                    \n{emoji.MoneyBag} *Piano a pagamento:* Saranno disponibili tutte le funzionalità del bot e le offerte avranno il tuo link affiliato. ",
                                                    reply_markup=keyboard_markup, parse_mode="Markdown")

    async def freePlan(self, dope):
        keyboard_markup = types.InlineKeyboardMarkup()
        keyboard_markup.row(*self.homeButtons())

        self.refresh = await types.message.Message.edit_text(self.refresh, text=f"{emoji.NoProblem} Ottimo {dope.from_user.first_name} hai scelto il piano Gratuito\
                                                                \n{emoji.Dog} Segui le istruzioni riportate di seguito per creare un nuovo bot.\
                                                                \n\n{emoji.First} Apri una chat con @BotFather e scrivi /newbot\
                                                                \n{emoji.Second} Segui le istruzioni per creare il bot finché raggiungi la schermata finale con il token\
                                                                \n{emoji.Third} Incolla qui il Token che @BotFather ti ha fornito\
                                                                \n\n{emoji.Asterisk} *Il Token non deve essere utilizzato da nessun altro bot!*",
                                                                reply_markup=keyboard_markup,  parse_mode="Markdown")

        self.inputSwitch = True
        self.input = None

        while True:
            await asyncio.sleep(0.0001)
            if type(self.input) is str:
                if self.input:
                    try:
                        diffuser(debug=False, telegramBotToken=self.input, adminID=dope.from_user.id)
                        self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.NoProblem} Token Impostato",
                                                                    reply_markup=keyboard_markup,  parse_mode="Markdown")
                        self.inputSwitch = False
                        self.input = None
                        break
                    except Exception as e:
                        logging.info(e)
                        self.refresh = await self.bot.send_message(dope.from_user.id, text=f"{emoji.Error} Errore Critico\
                                                                    \n{emoji.Asterisk} Riprova, ricorda di inviare *solo* il token.",
                                                                    reply_markup=keyboard_markup,  parse_mode="Markdown")
                        self.input = None

    async def pricedPlan(self, dope):
        pass


if __name__ == '__main__':
    asyncio.run(botMaster(debug=False, telegramBotToken="YOUR_TELEGRAM_BOT_TOKEN", adminID="123456789"))
