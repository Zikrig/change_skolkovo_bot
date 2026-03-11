from telebot import types
from datetime import datetime, timedelta
import calendar

def startKb():
    kb = types.InlineKeyboardMarkup(row_width=1)
    
    kb.add(
        types.InlineKeyboardButton("Создать новый тур", callback_data="createTour"),
        types.InlineKeyboardButton("Сводка туров", callback_data="summaryTour"),
        types.InlineKeyboardButton("Бюджет и переводы", callback_data="budgetAndTransfers"),
        types.InlineKeyboardButton("Подписаться на оповещения", callback_data="subscribeNotifications"),
    )
    
    return kb

def get_restaurants_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    restaurants = [
        {"name": "Кафе The Rink", "id": "rink"},
        {"name": "Ресторан Forum", "id": "forum"},
        {"name": "Ресторан Библиотека", "id": "library"},
        {"name": "Кафе Переделкино", "id": "peredelkino"},
        {"name": "Бистро Marta's Deli", "id": "marta"}
    ]
    for restaurant in restaurants:
        select_button = types.InlineKeyboardButton(
            text=restaurant['name'],
            callback_data=f"select_{restaurant['id']}"
        )
        keyboard.add(select_button)
    return keyboard

def get_time_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    # Добавляем кнопки для выбора времени
    keyboard.add(
        types.InlineKeyboardButton("🌅 Утро (08:00-12:00)", callback_data="time_morning"),
        types.InlineKeyboardButton("☀️ День (12:00-17:00)", callback_data="time_day"),
        types.InlineKeyboardButton("🌙 Вечер (17:00-23:59)", callback_data="time_evening"),
        types.InlineKeyboardButton("⏰ Другое время", callback_data="time_custom")
    )
    
    return keyboard

def get_calendar_keyboard(display_date=None):
    keyboard = types.InlineKeyboardMarkup(row_width=7)
    
    # Получаем текущую дату
    now = datetime.now()
    if display_date is None:
        display_date = now
    
    current_month = display_date.month
    current_year = display_date.year
    
    # Получаем календарь на текущий месяц
    cal = calendar.monthcalendar(current_year, current_month)
    
    # Добавляем названия дней недели (сокращенные)
    weekdays = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    keyboard.add(*[types.InlineKeyboardButton(text=day, callback_data="ignore") for day in weekdays])
    
    # Добавляем дни месяца
    for week in cal:
        row = []
        for day in week:
            if day == 0:  # Пустые дни в начале/конце месяца
                row.append(types.InlineKeyboardButton(text=" ", callback_data="ignore"))
            else:
                date = datetime(current_year, current_month, day)
                if date < now.replace(hour=0, minute=0, second=0, microsecond=0):
                    # Прошедшие даты делаем неактивными
                    row.append(types.InlineKeyboardButton(text=" ", callback_data="ignore"))
                else:
                    # Добавляем эмодзи для сегодняшнего дня
                    if date.date() == now.date():
                        text = f"🔵{day}"
                    else:
                        text = str(day)
                    row.append(types.InlineKeyboardButton(
                        text=text,
                        callback_data=f"date_{current_year}_{current_month}_{day}"
                    ))
        keyboard.add(*row)
    
    # Добавляем кнопки навигации
    nav_buttons = [
        types.InlineKeyboardButton(text="◀️", callback_data="prev_month"),
        types.InlineKeyboardButton(text=f"{calendar.month_abbr[current_month]} {current_year}", callback_data="ignore"),
        types.InlineKeyboardButton(text="▶️", callback_data="next_month")
    ]
    keyboard.add(*nav_buttons)
    
    return keyboard

def get_guests_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    # Добавляем кнопки для выбора количества гостей
    keyboard.add(
        types.InlineKeyboardButton("1-8 гостей", callback_data="guests_1_8"),
        types.InlineKeyboardButton("8-15 гостей", callback_data="guests_8_15"),
        types.InlineKeyboardButton("15-25 гостей", callback_data="guests_15_25"),
        types.InlineKeyboardButton("Более 25 гостей", callback_data="guests_more"),
        types.InlineKeyboardButton("Указать точное число", callback_data="guests_custom")
    )
    
    return keyboard

def get_final_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    
    # Добавляем кнопки для финального этапа
    keyboard.add(
        types.InlineKeyboardButton("📮 Отправить заявку", callback_data="submit_booking"),
        types.InlineKeyboardButton("✏️ Уточнить детали", callback_data="add_details")
    )
    
    return keyboard

def get_event_type_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    # Добавляем кнопки для выбора типа мероприятия (без эмодзи)
    keyboard.add(
        types.InlineKeyboardButton("День рождения", callback_data="event_birthday"),
        types.InlineKeyboardButton("Корпоратив", callback_data="event_corporate"),
        types.InlineKeyboardButton("Свадьба", callback_data="event_wedding"),
        types.InlineKeyboardButton("Выпускной", callback_data="event_graduation"),
        types.InlineKeyboardButton("Другое", callback_data="event_custom")
    )
    
    return keyboard

def get_yes_no_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    
    # Добавляем кнопки Да/Нет
    keyboard.add(
        types.InlineKeyboardButton("✅ Да", callback_data="yes"),
        types.InlineKeyboardButton("❌ Нет", callback_data="no")
    )
    
    return keyboard

def get_main_keyboard() -> types.InlineKeyboardMarkup:
    """Создает главное меню бота"""
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        types.InlineKeyboardButton("📝 Создать заявку", callback_data="booking_create")
    )
    return keyboard

def get_start_reply_keyboard():
    """Создает ReplyKeyboardMarkup с кнопкой /start"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
    keyboard.add(types.KeyboardButton("/start"))
    return keyboard