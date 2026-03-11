from telebot import TeleBot
from metrics import BotConfigProd
import traceback

def test_group_message():
    try:
        # Инициализируем бота
        config = BotConfigProd()
        bot = TeleBot(config.botToken)
        
        print(f"Используем токен: {config.botToken}")
        print(f"ID группы менеджеров: {config.managersGroupId}")
        
        # Пробуем отправить сообщение
        message = bot.send_message(
            config.managersGroupId,
            "Тестовое сообщение в группу менеджеров"
        )
        
        print(f"Сообщение успешно отправлено!")
        print(f"ID сообщения: {message.message_id}")
        
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        print("Полный стек ошибки:")
        print(traceback.format_exc())

if __name__ == "__main__":
    test_group_message() 