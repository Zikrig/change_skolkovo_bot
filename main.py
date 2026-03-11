from telebot import types, TeleBot
from handler import Bot
from metrics.config import loadEnv
from logs import setup_logger
import os
from amomodule import AmoModule
from amomodule.config import start_token_refresher
from threading import Thread
from time import sleep
from db import getAllBooking, BkType, changeBookingMsgId, changeBookingStatus, managerById
from pkg.userFuncs import format_booking_message, send_feedback_request

def main():
    # Загружаем конфигурацию
    env = loadEnv(os.getenv("MODE", "dev"))
    
    # Настраиваем логирование
    logger = setup_logger("bot")

    # Запускаем автообновление токенов AmoCRM
    start_token_refresher()

    # Создаем экземпляр бота
    bot = Bot(env, logger)

    #Экземпляр амомодуля
    bot.amoModule = AmoModule()

    def statusChange(bot: TeleBot):
        bks = getAllBooking()
        lds = bot.amoModule.getLeadsList()
        print(f"=== lds (статусы из amoCRM): {len(lds)} сделок, первые 5: {list(lds.keys())[:5]}")
        print("=== amo_lead_id в базе и их статусы:")
        for b in bks:
            print(f"  id={b['id']} amo_lead_id={b['amo_lead_id']} status={b['status']}")
        for b in bks:
            if not b['amo_lead_id']:
                print(f"Заявка {b['id']} не имеет amo_lead_id, пропускаем")
                continue
            if b['amo_lead_id'] not in lds:
                print(f"Сделка {b['amo_lead_id']} не найдена в amoCRM, пропускаем")
                continue
            if not isinstance(lds[b['amo_lead_id']], list):
                print(f"Сделка {b['amo_lead_id']} ещё не активирована в amoCRM, пропускаем")
                continue
            old_status = b["status"]
            amo_status_id = lds[b['amo_lead_id']][0]
            print(f"Заявка {b['id']} amo_lead_id={b['amo_lead_id']} old_status={old_status} amo_status_id={amo_status_id}")
            if amo_status_id == "51290329":
                new_status = "new"
            elif amo_status_id in ["142", "51292999"]:
                new_status = "completed"
            elif amo_status_id == "143":
                new_status = "closed"
            else:
                print(f"Статус {amo_status_id} не обрабатывается, пропускаем")
                continue
            if old_status != new_status:
                print(f"Заявка {b['amo_lead_id']} поменяла статус: {old_status} -> {new_status}")
                changeBookingStatus(b['id'], new_status)
                b["status"] = new_status
                b["manager_name"] = managerById(lds[b['amo_lead_id']][1])
                print(b['message_id'], "----------=-=-=-=-===============")
                # Новая логика отправки в группу менеджеров
                from db import engine, Booking as BookingModel
                from sqlalchemy.orm import sessionmaker
                session = sessionmaker()(bind=engine)
                booking = session.query(BookingModel).filter_by(id=b['id']).first()
                if new_status == "new" and booking and not booking.notified_in_group:
                    # Отправляем заявку в группу
                    msg = format_booking_message(booking)
                    sent = bot.send_message(bot.botConfig.managersGroupId, msg)
                    booking.message_id = sent.message_id
                    booking.notified_in_group = True
                    session.commit()
                elif b["message_id"] is not None:
                    bot.delete_message(bot.botConfig.managersGroupId, int(b["message_id"]))
                    mid = bot.send_message(bot.botConfig.managersGroupId, format_booking_message(booking)).message_id
                    changeBookingMsgId(b['id'], mid)
                print(f"old_status: {old_status}, new_status: {new_status}")
                if new_status == "completed":
                    if booking:
                        print(f"booking.user: {getattr(booking, 'user', None)}, chat_id: {getattr(booking.user, 'chat_id', None)}")
                        send_feedback_request(bot, booking)
                session.close()
            else:
                print(f"Заявка {b['id']} статус не изменился: {old_status}")

    def amoHandler(bot):
        while True:
            sleep(5)
            bot.amoModule.getAllLeads()  # обновляет self._listLeads
            try:
                statusChange(bot)
            except Exception as e:
                print(f"Ошибка в statusChange: {e}")

    Thread(target=amoHandler, args=(bot,)).start()
    
    # Регистрируем обработчики
    bot.commandHandler()
    bot.messageHandler()
    bot.keyBoardHandler()
    bot.adminHandler()
    
    # Удаляем webhook перед запуском
    bot.remove_webhook()
    
    # Запускаем бота
    print("Бот запущен")
    bot.polling(none_stop=True)

if __name__ == "__main__":
    main()