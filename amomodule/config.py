import os
import json
from amomodule.authorize import refresh_tokens
import time

# --------------------  настройки  --------------------
SUBDOMAIN      = "organicskolkovo"                     # без https:// и / в конце
ACCESS_TOKEN   = "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIsImp0aSI6IjlmZWI2OGUyMDQxMTVhMjllMDAwMDUyNDc0MTQyOTkyNGY3MTA5NDZkOTdjNmJlOWNkODM3NDg1NWIxZjQwZGYwMDIzOTI5MTIxYjc0OGY0In0.eyJhdWQiOiJlYWEzMTU2My02ZDA0LTQ1NjktODA3Ni1iY2Q5OTllYzIwYTMiLCJqdGkiOiI5ZmViNjhlMjA0MTE1YTI5ZTAwMDA1MjQ3NDE0Mjk5MjRmNzEwOTQ2ZDk3YzZiZTljZDgzNzQ4NTViMWY0MGRmMDAyMzkyOTEyMWI3NDhmNCIsImlhdCI6MTc1MTIxMjg4NSwibmJmIjoxNzUxMjEyODg1LCJleHAiOjE3NTEyOTgzODYsInN1YiI6Ijg2NDg3NzAiLCJncmFudF90eXBlIjoiIiwiYWNjb3VudF9pZCI6MzA0NzEzNDYsImJhc2VfZG9tYWluIjoiYW1vY3JtLnJ1IiwidmVyc2lvbiI6Miwic2NvcGVzIjpbInB1c2hfbm90aWZpY2F0aW9ucyIsImZpbGVzIiwiY3JtIiwiZmlsZXNfZGVsZXRlIiwibm90aWZpY2F0aW9ucyJdLCJoYXNoX3V1aWQiOm51bGwsImFwaV9kb21haW4iOiJhcGktYi5hbW9jcm0ucnUifQ.bXNjCMPPiU8D6N6yULv78VkPIZFcqAhT4-8XQh8urO7sCttBSr8udtmjX_Phf6IR-zcDyIM7b3K7GqWJlU6D4jBQLm0TMwKJldYi5cPD_dprv3jFPwo048bcmC1tl_xTXx5DlHFQq0qpD1CKOEp5s--exhoyOQ-LEfugQ6iaDLf_9IMXlmlLRytB8us3ed1O1X6YZboQ5obNH6QNl73y7elVw836rAttHC7yTdtLAaAoP8djuQ3f9IjcQvltWZFddY5sqre8mDN2QgK5MhjAVqVUjHDPduYDBu_IiRyjjh7Fv8aV3MY--zmsNtsGaPjm4vgfGE6tjqA3QTjICPV73Q"   # действующий access-token
REFRESH_TOKEN  = "def50200feb258ad9e8a2b63126abfaee2df491766a3d88fde59b763c2608eb1430664b34596fef8233850f4eb127f83982a8a9f1aa68a055dc79732df54372d872aacfadc6d1b84599ffd229c51f3be6ee1555a2b2de6e62c484485047343d200d07df9c00d71ce87b3ca7265b973531bbf52cd9a22e40b337d69862eac2b62e3480bb01e648453b056e6641024e58659167394264da6eec49a8bd45d4084862b381268c16298cc6132a30a01f499a3e1276dd901ac412ff8a4b4a4c453d908539efe5a3e150703a005741ba90577851d5deb31beedb968b465c13680a117885dc8d74db1355a72ef51f77de248888caf042ef958e0333a37093f0dc77d25472b776b96c5ba7c4dad97340ebc04e299ee4eb42ef6ee34a622ce2bc44baf1f879ce2cff9957593f55fa74abd7d773206ce63a4b74321eb26f0440abf647772fa76ca2886527f6d0d53280be6595b92197d768fca5dd08b4bb643697149812d42a494020e992b1f13d7f6c055ac0733a24a0ce3c8056c445711969f15096884e6f84f8b44cff54be4a6bb0e86891ebde22006749c4752970db1c103f9ea33349273af84d666e7a077f4ab6f1ce034c7b91be9e8560b1bb317b0c13bc7f6a20201a5be0900339f0ec604f8951db1ae6bfdd9bf8e2431953f082190a43d1a2d6cd76c9357b6203ae46415384b3096"                  # refresh-token, чтобы продлевать сессию
CLIENT_ID      = "cf485309-e1d4-47c1-a295-a445d4c02c44"
CLIENT_SECRET  = "aqfSLlvdgiIZwt4DB3XTO1m5EJhvtvrsF1xAuqGnFqbMsUeYaj43Va4JP1FMknEu"
REDIRECT_URI   = "https://sever-web.ru"

PIPELINE_ID = 5867968
STATUS_ID   = 51290329

# Попытка загрузить токены из файла
TOKENS_PATH = os.path.join(os.path.dirname(__file__), "tokens.json")
def load_tokens():
    if os.path.exists(TOKENS_PATH):
        with open(TOKENS_PATH, 'r') as f:
            data = json.load(f)
            return data.get("access_token"), data.get("refresh_token")
    return None, None

def save_tokens(access_token, refresh_token):
    with open(TOKENS_PATH, 'w') as f:
        json.dump({
            "access_token": access_token,
            "refresh_token": refresh_token
        }, f)

def auto_refresh_tokens():
    global ACCESS_TOKEN, REFRESH_TOKEN
    ACCESS_TOKEN, REFRESH_TOKEN = load_tokens()
    while True:
        try:
            # Пробуем обновить токены
            tokens = refresh_tokens(
                REFRESH_TOKEN,
                SUBDOMAIN,
                CLIENT_ID,
                CLIENT_SECRET,
                REDIRECT_URI
            )
            ACCESS_TOKEN = tokens["access_token"]
            REFRESH_TOKEN = tokens["refresh_token"]
            save_tokens(ACCESS_TOKEN, REFRESH_TOKEN)
            break  # успех
        except Exception as e:
            print("[AMOCRM] Ошибка обновления токенов:", e)
            print("[AMOCRM] Жду 30 секунд и пробую снова...")
            time.sleep(30)  # 30 секунд

def start_token_refresher(interval_sec=480):
    """
    Запускает отдельный поток для регулярного обновления токенов AmoCRM.
    interval_sec: интервал обновления в секундах (по умолчанию 8 минут)
    """
    import threading
    def refresher():
        while True:
            try:
                # Читаем токены из файла
                access_token, refresh_token = load_tokens()
                print(f"[AMOCRM] Обновление токенов...")
                tokens = refresh_tokens(
                    refresh_token,
                    SUBDOMAIN,
                    CLIENT_ID,
                    CLIENT_SECRET,
                    REDIRECT_URI
                )
                # Сохраняем новые токены в файл
                save_tokens(tokens["access_token"], tokens["refresh_token"])
                print(f"[AMOCRM] Токены успешно обновлены в {time.strftime('%Y-%m-%d %H:%M:%S')}")
            except Exception as e:
                print(f"[AMOCRM] Ошибка обновления токенов: {e}")
            time.sleep(interval_sec)
    thread = threading.Thread(target=refresher, daemon=True)
    thread.start()

# Если токены невалидны — обновляем автоматически
# if __name__ != "__main__":
#     auto_refresh_tokens()

# 📋 Найденные воронки и статусы:

# 🔹 Воронка: Воронка (ID: 5867968)
#    └─ Статус: Неразобранное (ID: 51290326)
#    └─ Статус: Новая заявка (ID: 51290329)
#    └─ Статус: Озвучено предложение (ID: 51290332)
#    └─ Статус: Отправлена смета (ID: 51291682)
#    └─ Статус: Согласовали смету/в работе (ID: 51291685)
#    └─ Статус: Согласование договора (ID: 51290338)
#    └─ Статус: Договор подписан (ID: 51291691)
#    └─ Статус: Внесена предоплата (ID: 51291694)
#    └─ Статус: Смета отправлена по подразделениям (ID: 51293080)
#    └─ Статус: В работе (ID: 51291697)
#    └─ Статус: Мероприятие проведено/ждем деньги (ID: 51292999)
#    └─ Статус: Мероприятие проведно/100% оплата (ID: 142)
#    └─ Статус: Закрыто и не реализовано (ID: 143)

PIPLINES = {
    "51290329": "Новая заявка",
    "51290332": "Озвучено предложение",
    "51291682": "Отправлена смета",
    "51291685": "Согласовали смету/в работе",
    "51290338": "Согласование договора",
    "51291691": "Договор подписан",
    "51291694": "Внесена предоплата",
    "51293080": "Смета отправлена по подразделениям",
    "51291697": "В работе",
    "51292999": "Мероприятие проведено/ждем деньги",
    "142": "Мероприятие проведено/100% оплата",
    "143": "Закрыто и не реализовано"
}