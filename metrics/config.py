from dotenv import load_dotenv
import os
import sqlite3

ADMINS = [965240931]
COMMANDS = ["start", "test_booking"]
MANAGERS_GROUP_ID = -1002612978685  # ID группы менеджеров

#Для разработки
class BotConfigDev:
    def __init__(self):
        load_dotenv('.envDev')
        
        #Переменные окружения
        self.botToken = os.getenv("BOT_TOKEN")
        self.adminList = ADMINS
        self.acceptCommand = COMMANDS
        self.managersGroupId = MANAGERS_GROUP_ID

#Для продакшина
class BotConfigProd:
    def __init__(self):
        load_dotenv('.envProd')
        
        #Переменные окружения
        self.botToken = os.getenv("BOT_TOKEN")
        self.adminList = ADMINS
        self.acceptCommand = COMMANDS
        self.managersGroupId = MANAGERS_GROUP_ID
        
#Загружаем переменную среду
def loadEnv(mode: str | None="dev") -> BotConfigDev | BotConfigProd:
    if mode == "dev":
        return BotConfigDev()
    else:
        return BotConfigProd()

#Тестирование
if __name__ == "__main__":
    print(loadEnv().botToken)

    conn = sqlite3.connect('db/db.sqlite3')
    cursor = conn.cursor()
    cursor.execute('ALTER TABLE managers ADD COLUMN chat_id TEXT;')
    conn.commit()
    conn.close()