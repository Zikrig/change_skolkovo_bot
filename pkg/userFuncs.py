from telebot import types
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from seversdk import sendMessage, editMessage, deleteMessage
from keyboards import *
from db import save_user_data, get_user_data, save_booking, Manager, Booking, Feedback, engine, User
import re
from keyboards import get_restaurants_keyboard, get_calendar_keyboard, get_time_keyboard, get_guests_keyboard, get_final_keyboard, get_event_type_keyboard, get_yes_no_keyboard, get_start_reply_keyboard
from datetime import datetime, timedelta
import calendar
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import pandas as pd
import io
from collections import defaultdict
import asyncio
import threading
import time
import os

#<--- Ветка добавления события --->

#Команда старт
def startMessage(bot, message: types.Message):
    sendMessage(bot, message, "Здравствуйте(Здесь необходимо вставить другой текст)!", startKb())

#Создать новый тур, редактируем сообщение
def createTour(bot, message: types.Message):
    ...

#Форма заполнения для нового тура
def createTourForm(bot, message: types.Message):
    ...
    
#Задать маршрут маршрут
def setRoute(bot, message: types.Message):
    ...
    
#Форма заполнения маршрута
def setRouteForm(bot, message: types.Message):
    ...

#Рассчитать время в пути
def calculateTimeRoute(bot, message: types.Message):
    ...

#Выгрузить расписание, так чтобы было удобно копировать
def uploadSchedule(bot, message: types.Message):
    ...
    
#Поменять маршрут
def changeRoute(bot, message: types.Message):
    ...
    
#Сохранить маршрут
def saveTour(bot, message: types.Message):
    ...
    
#Добавить событие
def addEvent(bot, message: types.Message):
    ...
    
#Форма заполнения события
def addEventForm(bot, message: types.Message):
    ...
    
#Посмотреть все события
def allEvents(bot, message: types.Message):
    ...
    
#<___ Ветка добавления события конец ___>


#<--- Ветка сводка туров --->

#Открыть сводку туров
def openSummaryTour(bot, message: types.Message):
    ...
    
#<___ Ветка сводка туров конец ___>

#<--- Ветка бюджет и переводы --->

#Внести факт расхода
def setExpenses(bot, message: types.Message):
    ...
    
#Выбрать категорию расчёта
def chooseCategoryExpenses(bot, message: types.Message):
    ...
    
#Сводка всех расходов
def summaryAllExpenses(bot, message: types.Message):
    ...
    
#Расчитать и сохранить расход
def calcExpensesAndSave(bot, message: types.Message):
    ...   
    
#Запланировать доходы
def setIncome(bot, message: types.Message):
    ...
    
#Выбрать тур
def selectTourByBudget(bot, message: types.Message):
    ...

#Выбрать тип дохода
def selectTypeIncome(bot, message: types.Message):
    ...

#Форма заполнения дохода
def formSaveIncome(bot, message: types.Message):
    ...
    
#Оценить план/факт по турам
def ratePlanForTour(bot, message: types.Message):
    ...

#<___ Ветка бюджет и переводы конец ___>

#<--- Ветка уведомления --->

#Выбрать тур
def chooseTourByNotification(bot, message: types.Message):
    ...
    
#Выбрать отслеживаемые события
def selectEventsForNotify(bot, message: types.Message):
    ...
    
#<___ Ветка уведомления конец ___>

def handle_start(bot, message):
    """Обработка команды /start"""
    # print(bot.amoModule.getAllLeads())  # Удалено для ускорения старта
    # Проверяем, не является ли пользователь менеджером
    session = sessionmaker()(bind=engine)
    manager = session.query(Manager).filter(Manager.chat_id == str(message.chat.id)).first()
    session.close()
    
    if manager:
        bot.send_message(
            message.chat.id,
            f"Здравствуйте, {manager.full_name}!\n"
            "Вы зарегистрированы как менеджер. "
            "Для работы с заявками перейдите в группу менеджеров."
        )
        return
    
    # Если это обычный пользователь, начинаем процесс бронирования
    bot.send_message(
        message.chat.id,
        "Добро пожаловать в бот ивент-агентства Organic Skolkovo! Я помогу Вам сформировать запрос на проведение мероприятия в нашем ресторане.\n"
        "Пожалуйста, напишите своё имя: на него будет оформлена заявка.",
        reply_markup=get_start_reply_keyboard()
    )
    
    # Сохраняем состояние пользователя
    save_user_data(message.chat.id, {"state": "waiting_name"})

def handle_name(bot, message):
    user_data = get_user_data(message.chat.id)
    if not user_data or user_data.get('state') != 'waiting_name':
        return
    name = message.text
    bot.send_message(message.chat.id, f"Приятно познакомиться, {name}! Поделитесь номером телефона для связи в формате +7XXXXXXXXXX (например, +79001234567).\n\nМенеджер свяжется с Вами, чтобы уточнить все детали.")
    save_user_data(message.chat.id, {"state": "waiting_phone", "name": name})

def handle_phone(bot, message):
    user_data = get_user_data(message.chat.id)
    if not user_data or user_data.get('state') != 'waiting_phone':
        return
    phone = message.text
    # Проверяем формат номера: +7 и 10 цифр
    if not re.match(r'^\+7\d{10}$', phone):
        bot.send_message(message.chat.id, "Пожалуйста, введите номер телефона в формате +7XXXXXXXXXX (например, +79001234567)")
        return
    
    save_user_data(message.chat.id, {"state": "waiting_restaurant", "phone": phone})
    bot.send_message(
        message.chat.id,
        "Спасибо! Пожалуйста, выберите ресторан, где планируется мероприятие.",
        reply_markup=get_restaurants_keyboard()
    )

def handle_restaurant_selection(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_restaurant':
        return
    print("=== handle_restaurant_selection вызвана ===")
    print(f"call.data: {call.data}")

    restaurant_id = call.data.split('_')[1]
    restaurant_names = {
        'rink': 'Кафе The Rink',
        'forum': 'Ресторан Forum',
        'library': 'Ресторан Библиотека',
        'peredelkino': 'Кафе Переделкино',
        'marta': 'Marta\'s Deli'
    }
    restaurant_name = restaurant_names.get(restaurant_id)
    print(f"restaurant_id: {restaurant_id}")
    print(f"restaurant_name: {restaurant_name}")

    if restaurant_name:
        save_user_data(call.from_user.id, {
            "state": "waiting_date",
            "selected_restaurant": restaurant_name
        })
        bot.answer_callback_query(call.id, f"Вы выбрали: {restaurant_name}")
        bot.send_message(
            call.message.chat.id,
            "Выберите дату мероприятия:",
            reply_markup=get_calendar_keyboard()
        )
    else:
        bot.answer_callback_query(call.id, "Ошибка выбора ресторана")

def handle_date_selection(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_date':
        return
    if call.data == "ignore":
        return
        
    # Получаем текущую дату из сообщения
    current_text = call.message.text
    current_month = None
    current_year = None
    
    # Пытаемся найти текущий месяц и год в тексте сообщения
    try:
        month_year = current_text.split(":")[1].strip()
        month_name, year = month_year.split()
        current_month = list(calendar.month_abbr).index(month_name)
        current_year = int(year)
    except:
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
    
    if call.data == "prev_month":
        # Переход к предыдущему месяцу
        if current_month == 1:
            new_month = 12
            new_year = current_year - 1
        else:
            new_month = current_month - 1
            new_year = current_year
            
        # Создаем новый календарь
        new_calendar = get_calendar_keyboard(datetime(new_year, new_month, 1))
        
        try:
            # Обновляем существующее сообщение
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"Выберите дату мероприятия: {calendar.month_abbr[new_month]} {new_year}",
                reply_markup=new_calendar
            )
        except Exception as e:
            # Игнорируем ошибку, если сообщение не изменилось
            pass
        return
        
    if call.data == "next_month":
        # Переход к следующему месяцу
        if current_month == 12:
            new_month = 1
            new_year = current_year + 1
        else:
            new_month = current_month + 1
            new_year = current_year
            
        # Создаем новый календарь
        new_calendar = get_calendar_keyboard(datetime(new_year, new_month, 1))
        
        try:
            # Обновляем существующее сообщение
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"Выберите дату мероприятия: {calendar.month_abbr[new_month]} {new_year}",
                reply_markup=new_calendar
            )
        except Exception as e:
            # Игнорируем ошибку, если сообщение не изменилось
            pass
        return
        
    # Обработка выбора даты
    if call.data.startswith('date_'):
        _, year, month, day = call.data.split('_')
        selected_date = datetime(int(year), int(month), int(day))
        
        # Сохраняем дату в формате дд.мм.гггг
        formatted_date = selected_date.strftime("%d.%m.%Y")
        
        # Сохраняем данные пользователя
        user_data = {
            "state": "waiting_time",
            "selected_date": formatted_date,
            "selected_restaurant": user_data.get("selected_restaurant")
        }
        save_user_data(call.from_user.id, user_data)
        
        bot.answer_callback_query(call.id, f"Выбрана дата: {formatted_date}")
        bot.send_message(
            call.message.chat.id,
            "Выберите удобное время для мероприятия:",
            reply_markup=get_time_keyboard()
        )

def handle_time_selection(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_time':
        return
    if call.data == "ignore":
        return
        
    user_data = get_user_data(call.from_user.id)
    if not user_data:
        return
    
    time_periods = {
        "time_morning": "утро (08:00-12:00)",
        "time_day": "день (12:00-17:00)",
        "time_evening": "вечер (17:00-23:59)",
        "time_custom": "другое время"
    }
    
    selected_period = time_periods.get(call.data)
    if not selected_period:
        return
    
    if call.data == "time_custom":
        # Сохраняем текущие данные пользователя
        save_user_data(call.from_user.id, {
            "state": "waiting_custom_time",
            "selected_time_period": selected_period,
            "selected_restaurant": user_data.get("selected_restaurant"),
            "selected_date": user_data.get("selected_date")
        })
        bot.send_message(
            call.message.chat.id,
            "Пожалуйста, введите время начала и окончания мероприятия в формате ЧЧ:ММ-ЧЧ:ММ\nНапример: 14:30-16:00"
        )
        return
    
    save_user_data(call.from_user.id, {
        "state": "waiting_guests",
        "selected_time_period": selected_period,
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date")
    })
    
    bot.answer_callback_query(call.id, f"Выбрано время: {selected_period}")
    bot.send_message(
        call.message.chat.id,
        "Выберите количество гостей:",
        reply_markup=get_guests_keyboard()
    )

def handle_custom_time(bot, message):
    user_data = get_user_data(message.chat.id)
    if not user_data:
        return
    
    # Проверяем формат времени (ЧЧ:ММ-ЧЧ:ММ)
    if not re.match(r'^([01]\d|2[0-3]):([0-5]\d)-([01]\d|2[0-3]):([0-5]\d)$', message.text):
        bot.send_message(message.chat.id, "Пожалуйста, введите время в формате ЧЧ:ММ-ЧЧ:ММ\nНапример: 14:30-16:00")
        return
    
    # Разбиваем время на начало и конец
    start_time, end_time = message.text.split('-')
    
    # Проверяем, что время окончания больше времени начала
    start_hours, start_minutes = map(int, start_time.split(':'))
    end_hours, end_minutes = map(int, end_time.split(':'))
    
    start_total_minutes = start_hours * 60 + start_minutes
    end_total_minutes = end_hours * 60 + end_minutes
    
    if end_total_minutes <= start_total_minutes:
        bot.send_message(message.chat.id, "Время окончания должно быть позже времени начала. Пожалуйста, введите корректное время.")
        return
    
    save_user_data(message.chat.id, {
        "state": "waiting_guests",
        "selected_time_period": f"другое время ({start_time}-{end_time})",
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date")
    })
    
    bot.send_message(
        message.chat.id,
        "Выберите количество гостей:",
        reply_markup=get_guests_keyboard()
    )

def handle_guests_selection(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_guests':
        return
    if call.data == "ignore":
        return
        
    user_data = get_user_data(call.from_user.id)
    if not user_data:
        return
    
    if call.data == "guests_custom":
        save_user_data(call.from_user.id, {
            "state": "waiting_custom_guests",
            "selected_time_period": user_data.get("selected_time_period"),
            "selected_restaurant": user_data.get("selected_restaurant"),
            "selected_date": user_data.get("selected_date")
        })
        bot.send_message(
            call.message.chat.id,
            "Пожалуйста, введите точное количество гостей (только число)"
        )
        return
    
    # Получаем диапазон гостей из callback_data
    guests_range = call.data.split('_', 1)[1]
    if guests_range == "more":
        guests_text = "более 25 гостей"
    elif '-' in guests_range:
        guests_text = f"{guests_range.replace('-', '-')} гостей"
    elif '_' in guests_range:
        # Например, '1_8' -> '1-8 гостей'
        min_guests, max_guests = guests_range.split('_')
        guests_text = f"{min_guests}-{max_guests} гостей"
    else:
        guests_text = f"{guests_range} гостей"
    
    # Проверяем наличие всех необходимых данных
    if not all([
        user_data.get("selected_restaurant"),
        user_data.get("selected_date"),
        user_data.get("selected_time_period")
    ]):
        bot.send_message(
            call.message.chat.id,
            "Произошла ошибка при сохранении данных. Пожалуйста, начните бронирование заново."
        )
        return
    
    # Сохраняем данные бронирования
    booking_data = {
        "selected_guests": guests_text,
        "selected_time_period": user_data.get("selected_time_period"),
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date")
    }
    
    save_user_data(call.from_user.id, {
        "state": "waiting_confirmation",
        **booking_data
    })
    
    bot.answer_callback_query(call.id, f"Выбрано количество гостей: {guests_text}")
    bot.send_message(
        call.message.chat.id,
        f"Отлично! Вся информация заполнена:\n\n"
        f"🏪 Ресторан: {user_data.get('selected_restaurant')}\n"
        f"📅 Дата: {user_data.get('selected_date')}\n"
        f"⏰ Время: {user_data.get('selected_time_period')}\n"
        f"👥 Количество гостей: {guests_text}\n\n"
        f"Вы можете подать заявку или уточнить дополнительные детали.",
        reply_markup=get_final_keyboard()
    )

def handle_custom_guests(bot, message):
    user_data = get_user_data(message.chat.id)
    if not user_data:
        return
    
    # Проверяем, что введено число
    if not message.text.isdigit():
        bot.send_message(message.chat.id, "Пожалуйста, введите только число")
        return
    
    guests_count = int(message.text)
    if guests_count <= 0:
        bot.send_message(message.chat.id, "Количество гостей должно быть положительным числом")
        return
    
    guests_text = f"{guests_count} гостей"
    
    # Проверяем наличие всех необходимых данных
    if not all([
        user_data.get("selected_restaurant"),
        user_data.get("selected_date"),
        user_data.get("selected_time_period")
    ]):
        bot.send_message(
            message.chat.id,
            "Произошла ошибка при сохранении данных. Пожалуйста, начните бронирование заново."
        )
        return
    
    # Сохраняем данные бронирования
    booking_data = {
        "selected_guests": guests_text,
        "selected_time_period": user_data.get("selected_time_period"),
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date")
    }
    
    save_user_data(message.chat.id, {
        "state": "waiting_confirmation",
        **booking_data
    })
    
    bot.send_message(
        message.chat.id,
        f"Отлично! Вся информация заполнена:\n\n"
        f"🏪 Ресторан: {user_data.get('selected_restaurant')}\n"
        f"📅 Дата: {user_data.get('selected_date')}\n"
        f"⏰ Время: {user_data.get('selected_time_period')}\n"
        f"👥 Количество гостей: {guests_count}\n\n"
        f"Вы можете подать заявку или уточнить дополнительные детали.",
        reply_markup=get_final_keyboard()
    )

def handle_final_selection(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_confirmation':
        return
    if call.data == "ignore":
        return
        
    user_data = get_user_data(call.from_user.id)
    if not user_data:
        return
    
    if call.data == "submit_booking":
        # Сначала отправляем сообщение пользователю
        try:
            bot.answer_callback_query(call.id, "Заявка подана!")
            bot.send_message(
                call.message.chat.id,
                f"Спасибо! Ваша заявка принята.\n\n"
                f"🏪 Ресторан: {user_data.get('selected_restaurant')}\n"
                f"📅 Дата: {user_data.get('selected_date')}\n"
                f"⏰ Время: {user_data.get('selected_time_period')}\n"
                f"👥 Количество гостей: {user_data.get('selected_guests')}\n\n"
                f"Наш менеджер свяжется с вами в течение суток."
            )
        except Exception as e:
            print(f"Ошибка при отправке сообщения пользователю: {e}")
        
        # Затем сохраняем заявку и создаём сделку в amoCRM
        booking_data = {
            "selected_guests": user_data.get("selected_guests"),
            "selected_time_period": user_data.get("selected_time_period"),
            "selected_restaurant": user_data.get("selected_restaurant"),
            "selected_date": user_data.get("selected_date")
        }
        save_booking(call.from_user.id, booking_data, bot, call.message)
        
        save_user_data(call.from_user.id, {"state": "completed"})
        
    elif call.data == "add_details":
        save_user_data(call.from_user.id, {"state": "waiting_event_type"})
        bot.send_message(
            call.message.chat.id,
            "Выберите тип мероприятия:",
            reply_markup=get_event_type_keyboard()
        )
        
    elif call.data == "postpone_booking":
        save_user_data(call.from_user.id, {"state": "postponed"})
        bot.send_message(
            call.message.chat.id,
            "Хорошо! Вы можете вернуться к бронированию позже. Все введенные данные будут сохранены."
        )

def handle_event_type(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_event_type':
        return
    if call.data == "ignore":
        return
        
    user_data = get_user_data(call.from_user.id)
    if not user_data:
        return
    
    if call.data == "event_custom":
        save_user_data(call.from_user.id, {
            "state": "waiting_custom_event_type",
            "selected_guests": user_data.get("selected_guests"),
            "selected_time_period": user_data.get("selected_time_period"),
            "selected_restaurant": user_data.get("selected_restaurant"),
            "selected_date": user_data.get("selected_date")
        })
        bot.send_message(
            call.message.chat.id,
            "Пожалуйста, введите тип мероприятия:"
        )
        return
    
    event_type = call.data.split('_')[1]
    event_types = {
        "birthday": "День рождения",
        "corporate": "Корпоратив",
        "wedding": "Свадьба",
        "graduation": "Выпускной"
    }
    
    selected_event_type = event_types.get(event_type, event_type)
    
    save_user_data(call.from_user.id, {
        "state": "waiting_animation",
        "event_type": selected_event_type,
        "selected_guests": user_data.get("selected_guests"),
        "selected_time_period": user_data.get("selected_time_period"),
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date")
    })
    
    bot.answer_callback_query(call.id, f"Выбран тип мероприятия: {selected_event_type}")
    bot.send_message(
        call.message.chat.id,
        "Добавить анимационную программу для детей?",
        reply_markup=get_yes_no_keyboard()
    )

def handle_animation(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_animation':
        return
    # Определяем выбор пользователя
    has_animation = call.data == "yes"
    save_user_data(call.from_user.id, {
        "state": "waiting_decorations",
        "has_animation": has_animation
    })
    bot.answer_callback_query(call.id, f"Анимация: {'Да' if has_animation else 'Нет'}")
    bot.send_message(
        call.message.chat.id,
        "Добавить украшения?",
        reply_markup=get_yes_no_keyboard()
    )

def handle_decorations(bot, call):
    user_data = get_user_data(call.from_user.id)
    if not user_data or user_data.get('state') != 'waiting_decorations':
        return
    has_decorations = call.data == "yes"
    save_user_data(call.from_user.id, {
        "state": "waiting_preferences",
        "has_decorations": has_decorations
    })
    bot.answer_callback_query(call.id, f"Украшения: {'Да' if has_decorations else 'Нет'}")
    bot.send_message(
        call.message.chat.id,
        "Есть ли у вас особые пожелания? Если нет — просто отправьте 'нет'."
    )

def handle_preferences(bot, message):
    user_data = get_user_data(message.chat.id)
    if not user_data or user_data.get('state') != 'waiting_preferences':
        return
    save_user_data(message.chat.id, {"state": "completed", "preferences": message.text})

    # Сначала отправляем сообщение пользователю
    bot.send_message(
        message.chat.id,
        f"Спасибо! Ваша заявка принята.\n\n"
        f"🏪 Ресторан: {user_data.get('selected_restaurant')}\n"
        f"📅 Дата: {user_data.get('selected_date')}\n"
        f"⏰ Время: {user_data.get('selected_time_period')}\n"
        f"👥 Количество гостей: {user_data.get('selected_guests')}\n"
        f"🎉 Тип мероприятия: {user_data.get('event_type') or 'Не указано'}\n"
        f"🎨 Анимация: {'Да' if user_data.get('has_animation') else 'Нет'}\n"
        f"✨ Украшения: {'Да' if user_data.get('has_decorations') else 'Нет'}\n"
        f"💭 Пожелания: {message.text if message.text else 'Нет'}\n\n"
        f"Наш менеджер свяжется с вами в течение суток."
    )

    # Затем сохраняем заявку и создаём сделку в amoCRM
    booking_data = {
        "selected_guests": user_data.get("selected_guests"),
        "selected_time_period": user_data.get("selected_time_period"),
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date"),
        "event_type": user_data.get("event_type"),
        "has_animation": user_data.get("has_animation"),
        "has_decorations": user_data.get("has_decorations"),
        "preferences": message.text
    }
    save_booking(message.chat.id, booking_data, bot)

def handle_confirmation_summary(bot, message):
    """Обработка резюме по заявке"""
    print(f"=== Обработка резюме по заявке ===")
    print(f"message.chat.id: {message.chat.id}")
    print(f"message.text: {message.text}")
    
    # Получаем данные пользователя
    user_data = get_user_data(message.chat.id)
    if not user_data:
        return
        
    state = user_data.get('state')
    if state != 'waiting_confirmation_summary':
        return
        
    booking_id = user_data.get('booking_id')
    if not booking_id:
        return
        
    # Получаем информацию о заявке
    session = sessionmaker()(bind=engine)
    booking = session.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        bot.send_message(message.chat.id, "Заявка не найдена")
        session.close()
        return
        
    # Сохраняем резюме и подтверждаем заявку
    booking.completion_comment = message.text
    booking.status = "confirmed"
    booking.confirmed_at = datetime.now() # Записываем время подтверждения
    session.commit()
    
    # Обновляем сообщение в группе
    keyboard = get_booking_keyboard(
        booking.id,
        "confirmed",
        booking.manager_id,
        booking.manager_id
    )
    try:
        bot.edit_message_text(
            format_booking_message(booking),
            bot.botConfig.managersGroupId,
            booking.message_id,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    except Exception as e:
        bot.logger.error(f"Ошибка при обновлении сообщения в группе: {e}")
        
    # Очищаем состояние пользователя
    save_user_data(message.chat.id, {})
    
    # Отправляем уведомление клиенту
    try:
        bot.send_message(
            booking.user.chat_id,
            "Ваша заявка подтверждена! Мы ждем вас в указанное время."
        )
    except Exception as e:
        bot.logger.error(f"Ошибка при отправке уведомления клиенту: {e}")
        
    # Отправляем подтверждение менеджеру
    bot.send_message(
        message.chat.id,
        "Заявка успешно подтверждена. Резюме сохранено."
    )
    
    session.close()

def handle_decline_reason(bot, message):
    """Обработка причины отказа от обработки заявки"""
    print(f"=== Обработка причины отказа от обработки ===")
    print(f"message.chat.id: {message.chat.id}")
    print(f"message.text: {message.text}")
    
    # Получаем данные пользователя
    user_data = get_user_data(message.chat.id)
    if not user_data:
        return
        
    state = user_data.get('state')
    if state != 'waiting_decline_reason':
        return
        
    booking_id = user_data.get('booking_id')
    if not booking_id:
        return
        
    # Получаем информацию о заявке
    session = sessionmaker()(bind=engine)
    booking = session.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        bot.send_message(message.chat.id, "Заявка не найдена")
        session.close()
        return
        
    # Сохраняем причину отказа и возвращаем заявку в статус new
    booking.rejection_reason = message.text
    booking.status = "new"  # Возвращаем в статус new
    booking.manager_id = None  # Очищаем менеджера
    booking.manager_name = None  # Очищаем имя менеджера
    booking.rejected_at = datetime.now() # Записываем время отклонения
    session.commit()
    
    # Обновляем сообщение в группе
    keyboard = get_booking_keyboard(
        booking.id,
        "new",  # Возвращаем в статус new
        None,  # Нет текущего менеджера
        None  # Нет текущего менеджера
    )
    try:
        bot.edit_message_text(
            format_booking_message(booking),
            bot.botConfig.managersGroupId,
            booking.message_id,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    except Exception as e:
        bot.logger.error(f"Ошибка при обновлении сообщения в группе: {e}")
        
    # Очищаем состояние пользователя
    save_user_data(message.chat.id, {})
    
    # Отправляем подтверждение менеджеру
    bot.send_message(
        message.chat.id,
        "Вы отказались от обработки заявки. Заявка возвращена в статус 'Новая'."
    )
    
    session.close()

def handle_completion_summary(bot, message):
    """Обработчик подтверждения завершения мероприятия"""
    try:
        print(f"=== Обработка комментария завершения ===")
        print(f"message.chat.id: {message.chat.id}")
        print(f"message.text: {message.text}")
        
        # Получаем данные пользователя
        user_data = get_user_data(message.chat.id)
        if not user_data:
            bot.send_message(message.chat.id, "Ошибка: данные пользователя не найдены")
            return
            
        state = user_data.get('state')
        if state != 'waiting_completion_summary':
            return
            
        booking_id = user_data.get('booking_id')
        if not booking_id:
            bot.send_message(message.chat.id, "Ошибка: ID заявки не найден")
            return
            
        # Получаем информацию о заявке
        Session = sessionmaker(bind=engine)
        session = Session()
        booking = session.query(Booking).filter_by(id=booking_id).first()
        
        if not booking:
            bot.send_message(message.chat.id, "Ошибка: заявка не найдена")
            session.close()
            return
            
        # Обновляем статус заявки
        booking.status = "completed"
        booking.completion_comment = message.text
        booking.completed_at = datetime.now() # Записываем время завершения
        session.commit()
        
        # Отправляем уведомление пользователю и начинаем опрос
        try:
            # Форматируем дату
            date_obj = datetime.strptime(booking.booking_date, "%d.%m.%Y")
            formatted_date = date_obj.strftime("%d %B")
            
            # Создаем клавиатуру
            keyboard = InlineKeyboardMarkup(row_width=1)
            keyboard.add(
                InlineKeyboardButton("🎬 МОТОР", callback_data="feedback_start")
            )
            
            # Отправляем сообщение
            bot.send_message(
                booking.user.chat_id,
                f"*{booking.user.name}*, добрый день!\n\n"
                f"Знаем, что у Вас прошло мероприятие *{formatted_date}* в ресторане *{booking.restaurant}*. "
                f"Мы надеемся, что ваше событие было по-настоящему особенным! 🎉\n\n"
                f"Поделитесь Вашими впечатлениями о прошедшем мероприятии?",
                reply_markup=keyboard,
                parse_mode="Markdown"
            )
            
            # Сохраняем состояние пользователя
            save_user_data(booking.user.chat_id, {
                "state": "waiting_feedback_start"
            })
            
            # Запускаем таймер для напоминания и автоматического завершения
            start_feedback_reminder(bot, booking.user.chat_id, None)
            
        except Exception as e:
            print(f"Ошибка при отправке уведомления пользователю: {e}")
        
        # Обновляем сообщение в группе
        try:
            keyboard = get_booking_keyboard(
                booking.id,
                "completed",
                booking.manager_id,
                booking.manager_id
            )
            
            bot.edit_message_text(
                format_booking_message(booking),
                bot.botConfig.managersGroupId,
                booking.message_id,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"Ошибка при обновлении сообщения в группе: {e}")
        
        # Очищаем состояние пользователя
        save_user_data(message.chat.id, {})
        
        # Отправляем подтверждение менеджеру
        bot.send_message(
            message.chat.id,
            f"✅ Мероприятие успешно отмечено как проведенное!\n\nКомментарий: {message.text}"
        )
        
        session.close()
        
    except Exception as e:
        print(f"Ошибка в handle_completion_summary: {e}")
        bot.send_message(message.chat.id, f"Произошла ошибка: {str(e)}")

def send_feedback_request(bot, booking):
    """Отправка формы обратной связи пользователю"""
    try:
        # Создаем клавиатуру для начала опроса
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        keyboard.add(
            types.InlineKeyboardButton("🎬 МОТОР", callback_data="feedback_start")
        )
        
        # Отправляем сообщение с формой обратной связи
        message = bot.send_message(
            booking.user.chat_id,
            "Спасибо, что выбрали наш ресторан! 🎉\n\n"
            "Пожалуйста, поделитесь своими впечатлениями о мероприятии. "
            "Это поможет нам стать лучше!",
            reply_markup=keyboard
        )
        
        # Запускаем напоминание через 10 минут
        start_feedback_reminder(bot, booking.user.chat_id, message.message_id)
        
        return True
    except Exception as e:
        print(f"Ошибка при отправке формы обратной связи: {e}")
        return False

# Модифицируем функцию save_booking для отправки уведомлений в группу менеджеров
def save_booking(chat_id: int, booking_data: dict, bot=None, msg: types.Message = None):
    """Сохранение заявки в базу данных"""
    from datetime import datetime
    
    try:
        session = sessionmaker()(bind=engine)
        user = session.query(User).filter(User.chat_id == str(chat_id)).first()
        if not user:
            print("Пользователь не найден")
            return None

        # Проверяем, нет ли уже заявки с этим amo_lead_id
        if 'amo_lead_id' in booking_data and booking_data['amo_lead_id']:
            existing = session.query(Booking).filter(Booking.amo_lead_id == booking_data['amo_lead_id']).first()
            if existing:
                print(f'Заявка с amo_lead_id={booking_data["amo_lead_id"]} уже существует, не создаём дубликат')
                return existing.id

        # Создаем новую заявку
        booking = Booking(
            user_id=user.id,
            restaurant=booking_data['selected_restaurant'],
            booking_date=booking_data['selected_date'],
            booking_time=booking_data['selected_time_period'],
            guests_count=booking_data['selected_guests'],
            event_type=booking_data.get('event_type'),
            has_animation=booking_data.get('has_animation', False),
            has_decorations=booking_data.get('has_decorations', False),
            preferences=booking_data.get('preferences'),
            status='Регулируется пользователем',
            created_at=datetime.now()
        )

        session.add(booking)
        session.commit()
        
        # Всегда создаём сделку в amoCRM
        try:
            # Подготавливаем данные для AmoCRM
            contact_name = user.name or f"Клиент {chat_id}"
            phone = user.phone or "+79000000000"
            lead_name = f"Заявка #{booking.id} - {user.name}"
            
            # Подготавливаем поля для AmoCRM
            field_values = {
                "Площадка": booking_data['selected_restaurant'],
                "Комментарий": f"Дата: {booking_data['selected_date']}, Время: {booking_data['selected_time_period']}"
            }
            
            # Добавляем количество гостей в комментарий (строкой)
            guests_text = booking_data.get('selected_guests')
            if guests_text:
                field_values["Комментарий"] += f", Количество гостей: {guests_text}"
            
            # Обрабатываем количество гостей - извлекаем минимальное число из диапазона
            guests_str = guests_text.replace(' гостей', '').replace('более ', '') if guests_text else ''
            try:
                if '-' in guests_str:
                    # Если есть диапазон (например, "15-25"), берем первое число
                    min_guests = int(guests_str.split('-')[0])
                else:
                    # Если одно число, используем его
                    min_guests = int(guests_str)
                field_values["Кол-во гостей"] = min_guests
            except ValueError:
                # Если не удалось преобразовать в число, оставляем как есть
                field_values["Кол-во гостей"] = guests_str
                print(f"Не удалось преобразовать количество гостей в число: {guests_str}")
            
            # Добавляем дополнительные поля если они есть
            if booking_data.get('event_type'):
                field_values["Комментарий"] += f", Тип: {booking_data['event_type']}"
            
            if booking_data.get('preferences'):
                field_values["Комментарий"] += f", Пожелания: {booking_data['preferences']}"
            
            # Добавляем услуги
            services = []
            if booking_data.get('has_animation'):
                services.append("Анимация")
            if booking_data.get('has_decorations'):
                services.append("Декор")
            if services:
                field_values["Услуги"] = services
            
            # Преобразуем дату в формат для AmoCRM
            try:
                date_obj = datetime.strptime(booking_data['selected_date'], '%d.%m.%Y')
                time_period = booking_data['selected_time_period']
                
                # Определяем время начала в зависимости от периода
                if 'утро' in time_period:
                    hour = 10  # 10:00
                elif 'день' in time_period:
                    hour = 14  # 14:00
                elif 'вечер' in time_period:
                    hour = 19  # 19:00
                else:
                    hour = 12  # По умолчанию 12:00
                
                # Формируем datetime в формате ISO для AmoCRM
                datetime_str = date_obj.replace(hour=hour, minute=0).strftime('%Y-%m-%dT%H:%M:00+03:00')
                field_values["Дата и время"] = datetime_str
                
                # Добавляем день недели
                days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
                day_of_week = days[date_obj.weekday()]
                field_values["День недели"] = day_of_week
                
            except Exception as e:
                print(f"Ошибка при обработке даты: {e}")
            
            booking.amo_lead_id = bot.amoModule.createLeads(contact_name, phone, lead_name, field_values)
            print("Создаем сделку в amoCRM")
            print(f"Отправляемые данные в AmoCRM:")
            print(f"  contact_name: {contact_name}")
            print(f"  phone: {phone}")
            print(f"  lead_name: {lead_name}")
            print(f"  field_values: {field_values}")
            session.commit()
        except Exception as e:
            print(f"Ошибка при создании сделки в amoCRM: {e}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
        
        return booking.id
        
    except Exception as e:
        print(f"Ошибка при сохранении заявки: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None
        
    finally:
        session.commit()
        session.close()

def handle_custom_event_type(bot, message):
    user_data = get_user_data(message.chat.id)
    if not user_data or user_data.get('state') != 'waiting_custom_event_type':
        return
    
    custom_event_type = message.text
    
    save_user_data(message.chat.id, {
        "state": "waiting_animation",
        "event_type": custom_event_type,
        "selected_guests": user_data.get("selected_guests"),
        "selected_time_period": user_data.get("selected_time_period"),
        "selected_restaurant": user_data.get("selected_restaurant"),
        "selected_date": user_data.get("selected_date")
    })
    
    bot.send_message(
        message.chat.id,
        f"Выбран тип мероприятия: {custom_event_type}\n\n"
        "Добавим анимационную программу для детей?",
        reply_markup=get_yes_no_keyboard()
    )

def clear_managers(bot, message):
    """Очистка базы данных от старых записей менеджеров"""
    session = sessionmaker()(bind=engine)
    try:
        # Удаляем всех менеджеров
        session.query(Manager).delete()
        session.commit()
        bot.send_message(
            message.chat.id,
            "База данных менеджеров очищена. Теперь вы можете зарегистрироваться заново.",
            parse_mode=None
        )
    except Exception as e:
        print(f"Ошибка при очистке базы данных: {e}")
        session.rollback()
        bot.send_message(
            message.chat.id,
            "Произошла ошибка при очистке базы данных.",
            parse_mode=None
        )
    finally:
        session.close()

def get_analytics_keyboard():
    """Создает клавиатуру для аналитики"""
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        types.InlineKeyboardButton("📊 Конверсия заявок", callback_data="analytics_conversion"),
        types.InlineKeyboardButton("⏱ Время реакции", callback_data="analytics_reaction_time")
    )
    return keyboard

def generate_conversion_report():
    """Генерирует отчет по конверсии заявок"""
    print("=== Генерация отчета по конверсии ===")
    session = sessionmaker()(bind=engine)
    try:
        # Получаем все заявки
        bookings = session.query(Booking).all()
        
        # Создаем DataFrame
        data = []
        for booking in bookings:
            data.append({
                'ID заявки': booking.id,
                'Ресторан': booking.restaurant,
                'Дата создания': booking.created_at,
                'Статус': booking.status,
                'Менеджер': booking.manager_name if booking.manager_name else 'Не назначен'
            })
        
        df = pd.DataFrame(data)
        
        # Создаем сводную таблицу по статусам
        status_counts = df['Статус'].value_counts()
        
        # Создаем Excel файл в памяти
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # Записываем детальные данные
            df.to_excel(writer, sheet_name='Детальные данные', index=False)
            
            # Записываем сводную таблицу
            status_counts.to_frame('Количество').to_excel(writer, sheet_name='Сводная таблица')
            
            # Добавляем график
            workbook = writer.book
            chart_sheet = workbook.add_worksheet('График')
            chart = workbook.add_chart({'type': 'pie'})
            
            # Получаем лист со сводной таблицей
            summary_sheet = writer.sheets['Сводная таблица']
            
            # Добавляем данные для графика
            chart.add_series({
                'name': 'Конверсия заявок',
                'categories': ['Сводная таблица', 1, 0, len(status_counts), 0],
                'values': ['Сводная таблица', 1, 1, len(status_counts), 1],
            })
            
            # Вставляем график
            chart_sheet.insert_chart('A1', chart)
        
        output.seek(0)
        return output
        
    except Exception as e:
        print(f"Ошибка при генерации отчета по конверсии: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None
    finally:
        session.close()

def generate_reaction_time_report():
    """Генерирует отчет по времени реакции"""
    print("=== Генерация отчета по времени реакции ===")
    session = sessionmaker()(bind=engine)
    try:
        # Получаем все заявки
        bookings = session.query(Booking).all()
        
        # Создаем DataFrame
        data = []
        for booking in bookings:
            created_time = booking.created_at
            
            # Рассчитываем время до каждого этапа в минутах
            time_to_taken = None
            if booking.taken_at:
                time_to_taken = (booking.taken_at - created_time).total_seconds() / 60
            
            time_to_confirmed = None
            if booking.confirmed_at and booking.taken_at:
                time_to_confirmed = (booking.confirmed_at - booking.taken_at).total_seconds() / 60
            
            time_to_rejected = None
            if booking.rejected_at and booking.taken_at:
                time_to_rejected = (booking.rejected_at - booking.taken_at).total_seconds() / 60
            
            time_to_completed = None
            if booking.completed_at and booking.confirmed_at:
                time_to_completed = (booking.completed_at - booking.confirmed_at).total_seconds() / 60
            
            time_to_cancelled = None
            if booking.cancelled_at and booking.confirmed_at:
                time_to_cancelled = (booking.cancelled_at - booking.confirmed_at).total_seconds() / 60
            
            data.append({
                'ID заявки': booking.id,
                'Ресторан': booking.restaurant,
                'Дата создания': created_time,
                'Статус': booking.status,
                'Менеджер': booking.manager_name if booking.manager_name else 'Не назначен',
                'Время до взятия в работу (мин)': time_to_taken,
                'Время от взятия до подтверждения (мин)': time_to_confirmed,
                'Время от взятия до отклонения (мин)': time_to_rejected,
                'Время от подтверждения до проведения (мин)': time_to_completed,
                'Время от подтверждения до отмены (мин)': time_to_cancelled
            })
        
        df = pd.DataFrame(data)
        
        # Создаем Excel файл в памяти
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # Записываем детальные данные
            df.to_excel(writer, sheet_name='Детальные данные', index=False)
            
            # Создаем сводную таблицу по среднему времени реакции
            avg_reaction_time = df[[
                'Время до взятия в работу (мин)',
                'Время от взятия до подтверждения (мин)',
                'Время от взятия до отклонения (мин)',
                'Время от подтверждения до проведения (мин)',
                'Время от подтверждения до отмены (мин)'
            ]].mean().reset_index()
            avg_reaction_time.columns = ['Этап', 'Среднее время (мин)']
            avg_reaction_time.to_excel(writer, sheet_name='Сводная таблица', index=False)
            
            # Добавляем график
            workbook = writer.book
            chart_sheet = workbook.add_worksheet('График')
            chart = workbook.add_chart({'type': 'column'})
            
            # Получаем лист со сводной таблицей
            summary_sheet = writer.sheets['Сводная таблица']
            
            # Добавляем данные для графика
            chart.add_series({
                'name':       '=Сводная таблица!$B$1',
                'categories': '=Сводная таблица!$A$2:$A$'+str(len(avg_reaction_time)+1),
                'values':     '=Сводная таблица!$B$2:$B$'+str(len(avg_reaction_time)+1),
            })
            
            # Вставляем график
            chart_sheet.insert_chart('A1', chart)
        
        output.seek(0)
        return output
        
    except Exception as e:
        print(f"Ошибка при генерации отчета по времени реакции: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None
    finally:
        session.close()

def handle_analytics_action(bot, call):
    """Обработка действий с аналитикой"""
    print(f"=== Обработка действия с аналитикой ===")
    print(f"call.data: {call.data}")
    print(f"call.from_user.id: {call.from_user.id}")
    
    # Проверяем, является ли пользователь администратором
    if not is_admin(bot, call.from_user.id):
        print("Пользователь не является администратором")
        bot.answer_callback_query(call.id, "Ошибка: доступно только администраторам")
        return
    
    try:
        if call.data == "analytics_conversion":
            print("Генерация отчета по конверсии")
            output = generate_conversion_report()
            if output:
                bot.send_document(
                    call.from_user.id,
                    output,
                    caption="📊 Отчет по конверсии заявок",
                    visible_file_name="conversion_report.xlsx"
                )
                bot.answer_callback_query(call.id, "Отчет по конверсии сформирован")
            else:
                bot.answer_callback_query(call.id, "Ошибка при формировании отчета")
                
        elif call.data == "analytics_reaction_time":
            print("Генерация отчета по времени реакции")
            output = generate_reaction_time_report()
            if output:
                bot.send_document(
                    call.from_user.id,
                    output,
                    caption="⏱ Отчет по времени реакции",
                    visible_file_name="reaction_time_report.xlsx"
                )
                bot.answer_callback_query(call.id, "Отчет по времени реакции сформирован")
            else:
                bot.answer_callback_query(call.id, "Ошибка при формировании отчета")
    
    except Exception as e:
        print(f"Ошибка при обработке действия с аналитикой: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        bot.answer_callback_query(call.id, "Произошла ошибка при формировании отчета")

def handle_analytics_command(bot, message):
    """Обработка команды /analytics"""
    print(f"=== Обработка команды analytics ===")
    print(f"message.chat.id: {message.chat.id}")
    
    # Проверяем, является ли пользователь администратором
    if not is_admin(bot, message.chat.id):
        print("Пользователь не является администратором")
        bot.send_message(message.chat.id, "Ошибка: доступно только администраторам")
        return
    
    bot.send_message(
        message.chat.id,
        "📊 Выберите тип аналитической выгрузки:",
        reply_markup=get_analytics_keyboard()
    )

def send_feedback_reminder(bot, user_id: int, message_id: int):
    """Отправляет напоминание о незавершенном опросе"""
    try:
        keyboard = InlineKeyboardMarkup(row_width=1)
        keyboard.add(
            InlineKeyboardButton("💬 Продолжить опрос", callback_data="feedback_start")
        )
        
        message = (
            "Ваша рецензия пока не дописана, а нашей творческой команде важно ваше мнение. "
            "Продолжим?)"
        )
        
        bot.send_message(
            user_id,
            message,
            reply_markup=keyboard
        )
        
    except Exception as e:
        print(f"Ошибка при отправке напоминания: {e}")

def start_feedback_reminder(bot, user_id: int, message_id: int):
    """Запускает таймер для напоминания и автоматического завершения"""
    def reminder_task():
        # Ждем 10 минут
        time.sleep(600)  # 10 минут = 600 секунд
        
        # Проверяем состояние пользователя
        user_data = get_user_data(user_id)
        if user_data and user_data.get('state', '').startswith('waiting_feedback_'):
            # Отправляем напоминание
            send_feedback_reminder(bot, user_id, message_id)
            
            # Запускаем таймер на автоматическое завершение
            time.sleep(82800)  # 23 часа = 82800 секунд
            
            # Проверяем состояние пользователя еще раз
            user_data = get_user_data(user_id)
            if user_data and user_data.get('state', '').startswith('waiting_feedback_'):
                # Очищаем состояние пользователя
                save_user_data(user_id, {})
                
                # Отправляем сообщение о завершении
                try:
                    bot.send_message(
                        user_id,
                        "Спасибо за ваше время! Если у вас появятся новые впечатления, "
                        "вы всегда можете поделиться ими с нами."
                    )
                except Exception as e:
                    print(f"Ошибка при отправке сообщения о завершении: {e}")
    
    # Запускаем таймер в отдельном потоке
    thread = threading.Thread(target=reminder_task)
    thread.daemon = True
    thread.start()

def handle_feedback_start(bot, call):
    """Обработчик начала опроса обратной связи"""
    try:
        # Создаем клавиатуру с жанрами
        keyboard = InlineKeyboardMarkup(row_width=2)
        genres = ["Фантастика", "Приключения", "Драма"]
        buttons = [InlineKeyboardButton(genre, callback_data=f"feedback_genre_{genre}") for genre in genres]
        keyboard.add(*buttons)
        
        # Отправляем сообщение с выбором жанра
        bot.edit_message_text(
            "Если бы Ваше мероприятие было бы фильмом, какой жанр он бы представлял?",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard
        )
        
        # Сохраняем состояние пользователя
        save_user_data(call.from_user.id, {
            "state": "waiting_feedback_genre"
        })
        
    except Exception as e:
        print(f"Ошибка в handle_feedback_start: {e}")

def handle_feedback_genre(bot, call):
    """Обработчик выбора жанра"""
    try:
        genre = call.data.split('_')[2]
        print(f"=== Обработка выбора жанра ===")
        print(f"Выбранный жанр: {genre}")
        
        # Создаем клавиатуру с наградами
        keyboard = InlineKeyboardMarkup(row_width=1)
        awards = [
            "1⃣ Первое место",
            "2⃣ Второе место",
            "3⃣ Третье место"
        ]
        buttons = [InlineKeyboardButton(award, callback_data=f"feedback_award_{i+1}") for i, award in enumerate(awards)]
        keyboard.add(*buttons)
        
        # Отправляем сообщение с выбором награды
        bot.edit_message_text(
            "Если бы наш шеф-повар был бы режиссером, какую награду бы он получил?\nОцените наш кулинарный шедевр:\n1⃣ Первое место: Оскар нашему шефу за кулинарное волшебство!\n2⃣ Второе место: Грамота от Союза кинематографистов за безупречную подачу!\n3⃣ Третье место: Ваше рукопожатие и пожелание творческих успехов.",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard
        )
        
        # Сохраняем выбранный жанр в базу данных
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            user = session.query(User).filter(User.chat_id == str(call.from_user.id)).first()
            if user:
                user.feedback_genre = genre
                user.state = 'waiting_feedback_award'
                session.commit()
                print(f"Сохранен жанр в базу: {genre}")
            else:
                print("Пользователь не найден в базе данных")
        except Exception as e:
            print(f"Ошибка при сохранении в базу: {e}")
            session.rollback()
        finally:
            session.close()
        
        # Также сохраняем в user_data для совместимости
        user_data = get_user_data(call.from_user.id)
        if not user_data:
            user_data = {}
        user_data['feedback_genre'] = genre
        user_data['state'] = 'waiting_feedback_award'
        save_user_data(call.from_user.id, user_data)
        print(f"Сохранены данные пользователя: {user_data}")
        
    except Exception as e:
        print(f"Ошибка в handle_feedback_genre: {e}")

def handle_feedback_award(bot, call):
    """Обработчик выбора награды"""
    try:
        award = call.data.split('_')[2]
        print(f"=== Обработка выбора награды ===")
        print(f"Выбранная награда: {award}")
        
        # Создаем клавиатуру с персонажами
        keyboard = InlineKeyboardMarkup(row_width=1)
        characters = [
            "Волшебник",
            "Гарфилд",
            "Ленивец из Зверополиса"
        ]
        buttons = [InlineKeyboardButton(char, callback_data=f"feedback_character_{i+1}") for i, char in enumerate(characters)]
        keyboard.add(*buttons)
        
        # Отправляем сообщение с выбором персонажа
        bot.edit_message_text(
            "Если бы наш сервис был персонажем фильма, с кем бы Вы его описали?\n\nЧитает мысли на расстоянии, как волшебник\nПриятный, но не расторопный, как Гарфилд\nБыл похож на ленивца из Зверополиса",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard
        )
        
        # Сохраняем выбранную награду в базу данных
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            user = session.query(User).filter(User.chat_id == str(call.from_user.id)).first()
            if user:
                user.feedback_award = award
                user.state = 'waiting_feedback_character'
                session.commit()
                print(f"Сохранена награда в базу: {award}")
            else:
                print("Пользователь не найден в базе данных")
        except Exception as e:
            print(f"Ошибка при сохранении в базу: {e}")
            session.rollback()
        finally:
            session.close()
        
        # Также сохраняем в user_data для совместимости
        user_data = get_user_data(call.from_user.id)
        if not user_data:
            user_data = {}
        user_data['feedback_award'] = award
        user_data['state'] = 'waiting_feedback_character'
        save_user_data(call.from_user.id, user_data)
        print(f"Сохранены данные пользователя: {user_data}")
        
    except Exception as e:
        print(f"Ошибка в handle_feedback_award: {e}")

def handle_feedback_character(bot, call):
    """Обработчик выбора персонажа"""
    try:
        character = call.data.split('_')[2]
        print(f"=== Обработка выбора персонажа ===")
        print(f"Выбранный персонаж: {character}")
        
        # Создаем клавиатуру с оценками
        keyboard = InlineKeyboardMarkup(row_width=1)
        ratings = [
            "⭐⭐⭐",
            "⭐⭐",
            "⭐"
        ]
        buttons = [InlineKeyboardButton(rating, callback_data=f"feedback_rating_{i+1}") for i, rating in enumerate(ratings)]
        keyboard.add(*buttons)
        
        # Отправляем сообщение с оценкой
        bot.edit_message_text(
            "Спасибо за Ваши ответы, остался один серьезный вопрос.\nОцените организацию мероприятия:\n\n⭐⭐⭐ - Всё идеально, команда сработала на высшем уровне! 💎\n⭐⭐ - Хорошо, но были небольшие нюансы 😊\n⭐ - Сервис оставил вопросы",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard
        )
        
        # Сохраняем выбранного персонажа в базу данных
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            user = session.query(User).filter(User.chat_id == str(call.from_user.id)).first()
            if user:
                user.feedback_character = character
                user.state = 'waiting_feedback_rating'
                session.commit()
                print(f"Сохранен персонаж в базу: {character}")
            else:
                print("Пользователь не найден в базе данных")
        except Exception as e:
            print(f"Ошибка при сохранении в базу: {e}")
            session.rollback()
        finally:
            session.close()
        
        # Также сохраняем в user_data для совместимости
        user_data = get_user_data(call.from_user.id)
        if not user_data:
            user_data = {}
        user_data['feedback_character'] = character
        user_data['state'] = 'waiting_feedback_rating'
        save_user_data(call.from_user.id, user_data)
        print(f"Сохранены данные пользователя: {user_data}")
        
    except Exception as e:
        print(f"Ошибка в handle_feedback_character: {e}")

def handle_feedback_rating(bot, call):
    """Обработчик оценки"""
    try:
        rating = call.data.split('_')[2]
        print(f"=== Обработка оценки ===")
        print(f"Выбранная оценка: {rating}")
        
        # Отправляем сообщение с просьбой оставить комментарий
        bot.edit_message_text(
            "Оцените наш сервис по шкале от \"я бы вернулся завтра\" до \"я бы сбежал отсюда вплавь\". И не стесняйтесь в комментариях!\nМожно использовать аудио, фото и текст)",
            call.message.chat.id,
            call.message.message_id
        )
        
        # Сохраняем оценку в базу данных
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            user = session.query(User).filter(User.chat_id == str(call.from_user.id)).first()
            if user:
                user.feedback_rating = int(rating)
                user.state = 'waiting_feedback_comment'
                session.commit()
                print(f"Сохранена оценка в базу: {rating}")
            else:
                print("Пользователь не найден в базе данных")
        except Exception as e:
            print(f"Ошибка при сохранении в базу: {e}")
            session.rollback()
        finally:
            session.close()
        
        # Также сохраняем в user_data для совместимости
        user_data = get_user_data(call.from_user.id)
        if not user_data:
            user_data = {}
        user_data['feedback_rating'] = rating
        user_data['state'] = 'waiting_feedback_comment'
        save_user_data(call.from_user.id, user_data)
        print(f"Сохранены данные пользователя: {user_data}")
        
    except Exception as e:
        print(f"Ошибка в handle_feedback_rating: {e}")

def handle_feedback_comment(bot, message):
    """Обработчик комментария к отзыву - принимает любые типы сообщений"""
    print("=== Обработка комментария ===")
    print(f"message.chat.id: {message.chat.id}")
    print(f"Тип сообщения: {message.content_type}")
    
    try:
        # Создаем сессию
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Получаем пользователя
        user = session.query(User).filter(User.chat_id == str(message.chat.id)).first()
        if not user:
            bot.send_message(message.chat.id, "Произошла ошибка при сохранении отзыва. Пожалуйста, начните опрос заново.")
            return
        
        # Отладочная информация о данных обратной связи
        print(f"=== Данные обратной связи из базы ===")
        print(f"feedback_genre: {user.feedback_genre}")
        print(f"feedback_award: {user.feedback_award}")
        print(f"feedback_character: {user.feedback_character}")
        print(f"feedback_rating: {user.feedback_rating}")
        
        # Находим последнюю завершенную заявку пользователя
        booking = session.query(Booking).filter(
            Booking.user_id == user.id,
            Booking.status == "completed"
        ).order_by(Booking.completed_at.desc()).first()
        
        if not booking:
            print(f"Завершенная заявка для пользователя {user.id} не найдена")
            # Можно создать обратную связь без привязки к заявке
        
        # Определяем тип контента и извлекаем информацию
        content_type = message.content_type
        content_info = ""
        
        if content_type == 'text':
            content_info = message.text
        elif content_type == 'voice':
            content_info = f"Голосовое сообщение (длительность: {message.voice.duration} сек)"
        elif content_type == 'audio':
            content_info = f"Аудиофайл: {message.audio.title or 'Без названия'}"
        elif content_type == 'photo':
            content_info = f"Фото"
        elif content_type == 'video':
            content_info = f"Видео (длительность: {message.video.duration} сек)"
        elif content_type == 'document':
            content_info = f"Документ: {message.document.file_name}"
        elif content_type == 'sticker':
            content_info = f"Стикер: {message.sticker.emoji}"
        else:
            content_info = f"Тип контента: {content_type}"
            
        # Создаем отзыв
        feedback = Feedback(
            user_id=user.id,
            booking_id=booking.id if booking else None,
            genre=user.feedback_genre,
            award=user.feedback_award,
            character_type=user.feedback_character,
            rating=user.feedback_rating,
            comment=content_info,
            created_at=datetime.now()
        )
        
        session.add(feedback)
        session.commit()
        
        # Сохраняем комментарий в пользователя
        user.feedback_comment = content_info
        user.state = 'idle'
        
        session.commit()
        
        # Пересылаем все ответы в группу менеджеров
        if booking:
            # Преобразуем оценку в текстовый формат
            rating_text = "Не указано"
            if user.feedback_rating:
                if user.feedback_rating == 1:
                    rating_text = "⭐ - Сервис оставил вопросы"
                elif user.feedback_rating == 2:
                    rating_text = "⭐⭐ - Хорошо, но были небольшие нюансы"
                elif user.feedback_rating == 3:
                    rating_text = "⭐⭐⭐ - Всё идеально, команда сработала на высшем уровне!"
                else:
                    rating_text = f"{user.feedback_rating}/3"
            
            feedback_message = (
                f"📝 ОБРАТНАЯ СВЯЗЬ ПО ЗАЯВКЕ #{booking.id}\n\n"
                f"👤 Клиент: {user.name or 'Не указано'}\n"
                f"📱 Телефон: {user.phone or 'Не указано'}\n"
                f"🏪 Ресторан: {booking.restaurant}\n"
                f"📅 Дата мероприятия: {booking.booking_date}\n"
                f"⏰ Время: {booking.booking_time}\n"
                f"👥 Гости: {booking.guests_count}\n\n"
                f"🎬 Жанр: {user.feedback_genre or 'Не указано'}\n"
                f"🏆 Награда: {user.feedback_award or 'Не указано'}\n"
                f"🎭 Персонаж: {user.feedback_character or 'Не указано'}\n"
                f"⭐ Оценка: {rating_text}\n"
                f"💬 Комментарий: {content_info}\n\n"
                f"📅 Дата отзыва: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            )
            
            # Сначала отправляем текстовое сообщение с информацией
            bot.send_message(bot.botConfig.managersGroupId, feedback_message)
            
            # Затем пересылаем оригинальное сообщение пользователя
            try:
                bot.forward_message(bot.botConfig.managersGroupId, message.chat.id, message.message_id)
            except Exception as e:
                print(f"Ошибка при пересылке сообщения: {e}")
                # Если не удалось переслать, отправляем информацию о типе контента
                bot.send_message(bot.botConfig.managersGroupId, f"📎 Тип контента: {content_type}")
        else:
            # Если заявка не найдена, отправляем базовую информацию
            # Преобразуем оценку в текстовый формат
            rating_text = "Не указано"
            if user.feedback_rating:
                if user.feedback_rating == 1:
                    rating_text = "⭐ - Сервис оставил вопросы"
                elif user.feedback_rating == 2:
                    rating_text = "⭐⭐ - Хорошо, но были небольшие нюансы"
                elif user.feedback_rating == 3:
                    rating_text = "⭐⭐⭐ - Всё идеально, команда сработала на высшем уровне!"
                else:
                    rating_text = f"{user.feedback_rating}/3"
            
            feedback_message = (
                f"📝 ОБРАТНАЯ СВЯЗЬ (заявка не найдена)\n\n"
                f"👤 Клиент: {user.name or 'Не указано'}\n"
                f"📱 Телефон: {user.phone or 'Не указано'}\n\n"
                f"🎬 Жанр: {user.feedback_genre or 'Не указано'}\n"
                f"🏆 Награда: {user.feedback_award or 'Не указано'}\n"
                f"🎭 Персонаж: {user.feedback_character or 'Не указано'}\n"
                f"⭐ Оценка: {rating_text}\n"
                f"💬 Комментарий: {content_info}\n\n"
                f"📅 Дата отзыва: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            )
            bot.send_message(bot.botConfig.managersGroupId, feedback_message)
        
        # Очищаем поля обратной связи ПОСЛЕ отправки сообщения
        user.feedback_genre = None
        user.feedback_award = None
        user.feedback_character = None
        user.feedback_rating = None
        session.commit()
        
        session.close()
        
        # Отправляем подтверждение в зависимости от типа контента
        if content_type == 'text':
            bot.send_message(message.chat.id, "Спасибо за ваш текстовый отзыв! Мы ценим ваше мнение.")
        elif content_type == 'voice':
            bot.send_message(message.chat.id, "Спасибо за голосовой отзыв! Мы ценим ваше мнение.")
        elif content_type == 'photo':
            bot.send_message(message.chat.id, "Спасибо за фото! Мы ценим ваше мнение.")
        elif content_type == 'video':
            bot.send_message(message.chat.id, "Спасибо за видео! Мы ценим ваше мнение.")
        else:
            bot.send_message(message.chat.id, "Спасибо за ваш отзыв! Мы ценим ваше мнение.")
        
    except Exception as e:
        print(f"Ошибка при создании отзыва: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        bot.send_message(message.chat.id, "Произошла ошибка при сохранении отзыва. Пожалуйста, начните опрос заново.")

def human_status(status):
    return {
        "new": "Новая заявка",
        "completed": "Мероприятие проведено",
        "closed": "Закрыто и не реализовано"
    }.get(status, status or "Неизвестно")

def format_booking_message(booking):
    """
    Форматирует сообщение с информацией о заявке для менеджеров и пользователя.
    booking — dict или ORM-объект с полями заявки.
    """
    def get(field, default=None):
        if isinstance(booking, dict):
            return booking.get(field, default)
        return getattr(booking, field, default)

    # Попытка получить имя и телефон из booking, если нет — из User
    name = get('name')
    phone = get('phone')
    if (not name or name == 'Не указано' or name == 'None') or (not phone or phone == 'Не указано' or phone == 'None'):
        # Пробуем получить user_id
        user_id = get('user_id')
        if user_id:
            try:
                from db import engine, User
                from sqlalchemy.orm import sessionmaker
                session = sessionmaker()(bind=engine)
                user = session.query(User).filter(User.id == user_id).first()
                if user:
                    if not name or name == 'Не указано' or name == 'None':
                        name = user.name or 'Не указано'
                    if not phone or phone == 'Не указано' or phone == 'None':
                        phone = user.phone or 'Не указано'
                session.close()
            except Exception as e:
                name = name or 'Не указано'
                phone = phone or 'Не указано'

    msg = (
        f"📋 {human_status(get('status'))} #{get('id', '—')}\n"
        f"\n"
        f"👤 Клиент: {name or 'Не указано'}\n"
        f"📱 Телефон: {phone or 'Не указано'}\n"
        f"\n"
        f"🏪 Ресторан: {get('selected_restaurant', get('restaurant', 'Не указано'))}\n"
        f"📅 Дата: {get('selected_date', get('booking_date', 'Не указано'))}\n"
        f"⏰ Время: {get('selected_time_period', get('booking_time', 'Не указано'))}\n"
        f"👥 Количество гостей: {get('selected_guests', get('guests_count', 'Не указано'))}\n"
        f"\n"
        f"📝 Дополнительная информация:\n"
        f"🎉 Тип мероприятия: {get('event_type', 'Не указано')}\n"
        f"🎨 Анимация: {'Да' if get('has_animation') else 'Нет'}\n"
        f"✨ Украшения: {'Да' if get('has_decorations') else 'Нет'}\n"
        f"💭 Пожелания: {get('preferences', 'Нет')}\n"
        f"\n"
        f"📊 Статус: {human_status(get('status'))}\n"
    )
    return msg