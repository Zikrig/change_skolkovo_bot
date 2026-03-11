from telebot import types
# from handler import Bot

def sendMessage(bot, message: types.Message, text: str, reply_markup = None) -> types.Message:
    bot.send_message(message.chat.id, text=text, reply_markup=reply_markup)

def editMessage(message: types.Message, text: str, reply_markup = None) -> types.Message:
    pass

def deleteMessage(message: types.Message) -> None:
    pass