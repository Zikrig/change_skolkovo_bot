from telebot import TeleBot, types
from metrics import BotConfigProd
from pkg import dispatcherMessage, dispatcherKeyboard
from pkg.userFuncs import *
from db import authUser, get_user_data, Manager, User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

class Bot(TeleBot):
    def __init__(self, botConfig: BotConfigProd, logger):
        super().__init__(token=botConfig.botToken, parse_mode="Markdown")
        self.botConfig = botConfig
        self.logger = logger
        
    def commandHandler(self):
        @self.message_handler(commands=['start'])
        def listen(message: types.Message):
            if not authUser(message):
                self.logger.info(f"Новый пользователь: {message.chat.id}")
            self.logger.info(f"Пользователь: {message.chat.id} ввёл команду: {message.text}")
            handle_start(self, message)
            
        @self.message_handler(commands=['register_manager'])
        def register_manager_command(message: types.Message):
            # Проверяем, не зарегистрирован ли уже пользователь как менеджер
            session = sessionmaker()(bind=engine)
            manager = session.query(Manager).filter(Manager.chat_id == str(message.chat.id)).first()
            session.close()
            
            if manager:
                self.send_message(message.chat.id, "Вы уже зарегистрированы как менеджер")
                return
                
            self.send_message(message.chat.id, "Пожалуйста, введите ваше полное имя, затем через пробел айди аккаунта в AmoCrm")
            save_user_data(message.chat.id, {"state": "registering_manager"})
            
        @self.message_handler(commands=['clear_managers'])
        def clear_managers_command(message: types.Message):
            clear_managers(self, message)
            
        @self.message_handler(commands=['test_group'])
        def test_group_command(message: types.Message):
            try:
                print(f"=== Тестирование отправки в группу ===")
                print(f"ID группы: {self.botConfig.managersGroupId}")
                print(f"Токен бота: {self.botConfig.botToken}")
                
                sent_message = self.send_message(
                    self.botConfig.managersGroupId,
                    "Тестовое сообщение в группу менеджеров"
                )
                print(f"Сообщение успешно отправлено, ID: {sent_message.message_id}")
                
                self.send_message(message.chat.id, "Тестовое сообщение отправлено в группу")
            except Exception as e:
                print(f"Ошибка при отправке тестового сообщения: {e}")
                print("Полный стек ошибки:")
                import traceback
                print(traceback.format_exc())
                self.send_message(message.chat.id, f"Ошибка при отправке тестового сообщения: {e}")
                
        @self.message_handler(commands=['test_booking'])
        def test_booking_command(message: types.Message):
            try:
                print(f"=== Создание тестовой заявки ===")
                
                # Создаем тестовые данные
                test_booking_data = {
                    'selected_restaurant': 'Ресторан Forum',
                    'selected_date': '25.06.2025',
                    'selected_time_period': 'вечер (17:00-23:59)',
                    'selected_guests': '10 гостей',
                    'event_type': 'День рождения',
                    'has_animation': True,
                    'has_decorations': True,
                    'preferences': 'Тестовая заявка'
                }
                
                # Сохраняем заявку
                save_booking(message.chat.id, test_booking_data, self, message)
                
                self.send_message(
                    message.chat.id,
                    "✅ Тестовая заявка создана\n\n" +
                    "Проверьте группу менеджеров и Bitrix24"
                )
                
            except Exception as e:
                print(f"Ошибка при создании тестовой заявки: {e}")
                print("Полный стек ошибки:")
                import traceback
                print(traceback.format_exc())
                self.send_message(
                    message.chat.id,
                    f"❌ Ошибка при создании тестовой заявки: {e}"
                )
                
        @self.message_handler(commands=['analytics'])
        def analytics_command(message: types.Message):
            handle_analytics_command(self, message)
            
    def messageHandler(self):
        @self.message_handler()
        def listen(message: types.Message):
            print("=== Получено сообщение ===")
            print(f"message.chat.id: {message.chat.id}")
            print(f"message.content_type: {message.content_type}")
            print(f"message.text: {message.text}")
            
            # Получаем данные пользователя
            user_data = get_user_data(message.chat.id)
            print(f"Данные пользователя: {user_data}")
            
            # Проверяем, существует ли пользователь и его состояние
            if not user_data:
                print("Данные пользователя не найдены. Игнорируем сообщение.")
                return
                
            state = user_data.get('state')
            print(f"Состояние пользователя: '{state}'")
            print(f"Тип переменной state: {type(state)}")
            print(f"Длина переменной state: {len(state)}")
            print(f"Результат сравнения со 'registering_manager': {state == 'registering_manager'}")
            
            # Обработка состояния регистрации менеджера (приоритет)
            if state == 'registering_manager':
                print("*** Вход в блок обработки 'registering_manager' ***")
                register_manager(self, message)
                return
            
            # Проверяем, является ли пользователь менеджером
            session = sessionmaker()(bind=engine)
            manager = session.query(Manager).filter(Manager.chat_id == str(message.chat.id)).first()
            session.close()
            
            # Если это менеджер, обрабатываем его специальные состояния
            if manager:
                if state == 'waiting_decline_reason':
                    handle_decline_reason(self, message)
                    return
                if state == 'waiting_confirmation_summary':
                    handle_confirmation_summary(self, message)
                    return
                if state == 'waiting_completion_summary':
                    handle_completion_summary(self, message)
                    return
                
                # Если это сообщение в группе менеджеров, игнорируем
                if str(message.chat.id) == str(self.botConfig.managersGroupId):
                    return
                
                # Если менеджер пишет вне группы и не в спец. состоянии, игнорируем
                return
            
            # Обработка состояний для обычных пользователей
            if state == 'waiting_name':
                handle_name(self, message)
            elif state == 'waiting_phone':
                handle_phone(self, message)
            elif state == 'waiting_preferences':
                handle_preferences(self, message)
            elif state == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
            elif state == 'waiting_custom_time':
                handle_custom_time(self, message)
            elif state == 'waiting_custom_guests':
                handle_custom_guests(self, message)
            elif state == 'waiting_custom_event_type':
                handle_custom_event_type(self, message)
            elif state == 'idle':
                self.send_message(
                    message.chat.id,
                    "Добро пожаловать! Я помогу вам организовать мероприятие. "
                    "Выберите действие в меню ниже.",
                    reply_markup=get_main_keyboard()
                )
            else:
                print(f"Неизвестное или несовместимое состояние: {state}")
                self.send_message(
                    message.chat.id,
                    "Произошла ошибка. Пожалуйста, начните сначала.",
                    reply_markup=get_main_keyboard()
                )
        
        # Добавляем обработчики для разных типов контента в состоянии waiting_feedback_comment
        @self.message_handler(content_types=['voice'])
        def handle_voice(message: types.Message):
            print("=== Получено голосовое сообщение ===")
            user_data = get_user_data(message.chat.id)
            if user_data and user_data.get('state') == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
        
        @self.message_handler(content_types=['photo'])
        def handle_photo(message: types.Message):
            print("=== Получено фото ===")
            user_data = get_user_data(message.chat.id)
            if user_data and user_data.get('state') == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
        
        @self.message_handler(content_types=['video'])
        def handle_video(message: types.Message):
            print("=== Получено видео ===")
            user_data = get_user_data(message.chat.id)
            if user_data and user_data.get('state') == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
        
        @self.message_handler(content_types=['audio'])
        def handle_audio(message: types.Message):
            print("=== Получено аудио ===")
            user_data = get_user_data(message.chat.id)
            if user_data and user_data.get('state') == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
        
        @self.message_handler(content_types=['document'])
        def handle_document(message: types.Message):
            print("=== Получен документ ===")
            user_data = get_user_data(message.chat.id)
            if user_data and user_data.get('state') == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
        
        @self.message_handler(content_types=['sticker'])
        def handle_sticker(message: types.Message):
            print("=== Получен стикер ===")
            user_data = get_user_data(message.chat.id)
            if user_data and user_data.get('state') == 'waiting_feedback_comment':
                handle_feedback_comment(self, message)
        
    def keyBoardHandler(self):
        @self.callback_query_handler(func=lambda call: True)
        def listenKeyboard(call: types.CallbackQuery):
            print(f"=== Получен callback-запрос ===")
            print(f"call.data: {call.data}")
            print(f"call.from_user.id: {call.from_user.id}")
            print(f"call.message.chat.id: {call.message.chat.id}")
        
            # Логируем нажатие кнопки
            self.logger.info(f"Пользователь: {call.message.chat.id} нажал кнопку: {call.data}")
            
            # Обработка действий с заявками
            if call.data.startswith('booking_'):
                # handle_booking_action(self, call)  # Функция не определена
                print(f"Получен callback для заявки: {call.data}")
                return
                
            # Обработка обратной связи
            if call.data.startswith('feedback_'):
                action = call.data.split('_')[1]
                if action == 'start':
                    handle_feedback_start(self, call)
                elif action == 'genre':
                    handle_feedback_genre(self, call)
                elif action == 'award':
                    handle_feedback_award(self, call)
                elif action == 'character':
                    handle_feedback_character(self, call)
                elif action == 'rating':
                    handle_feedback_rating(self, call)
                return
                
            # Обработка аналитики
            if call.data.startswith('analytics_'):
                handle_analytics_action(self, call)
                return
                
            # Обработка выбора ресторана
            if call.data.startswith("restaurant_") or call.data.startswith("select_"):
                handle_restaurant_selection(self, call)
                return
                
            # Обработка выбора даты
            if call.data.startswith("date_"):
                handle_date_selection(self, call)
                return
                
            # Обработка выбора времени
            if call.data.startswith("time_"):
                handle_time_selection(self, call)
                return
                
            # Обработка выбора количества гостей
            if call.data.startswith("guests_"):
                handle_guests_selection(self, call)
                return
                
            # Обработка финального выбора
            if call.data.startswith("final_"):
                handle_final_selection(self, call)
                return
                
            # Обработка выбора типа мероприятия
            if call.data.startswith("event_type_"):
                handle_event_type(self, call)
                return
                
            # Обработка выбора анимации
            if call.data.startswith("animation_"):
                handle_animation(self, call)
                return
                
            # Обработка выбора декораций
            if call.data.startswith("decorations_"):
                handle_decorations(self, call)
                return
            
            try:
                if not authUser(call.message):
                    self.logger.info(f"Новый пользователь: {call.message.chat.id}")
            
                if call.data == "ignore":
                    return
                
                user_data = get_user_data(call.message.chat.id)
                if not user_data:
                    return
                
                if user_data.get("state") == "waiting_restaurant":
                    handle_restaurant_selection(self, call)
                elif user_data.get("state") == "waiting_date":
                    handle_date_selection(self, call)
                elif user_data.get("state") == "waiting_time":
                    handle_time_selection(self, call)
                elif user_data.get("state") == "waiting_guests":
                    handle_guests_selection(self, call)
                elif user_data.get("state") == "waiting_confirmation":
                    handle_final_selection(self, call)
                elif user_data.get("state") == "waiting_event_type":
                    handle_event_type(self, call)
                elif user_data.get("state") == "waiting_animation":
                    handle_animation(self, call)
                elif user_data.get("state") == "waiting_decorations":
                    handle_decorations(self, call)
            except Exception as e:
                print(f"Ошибка в обработчике callback-запросов: {e}")
                import traceback
                print(f"Traceback: {traceback.format_exc()}")
                self.answer_callback_query(call.id, "Произошла ошибка при обработке запроса")
        
    def adminHandler(self):
        @self.message_handler()
        def listen(message: types.Message):
            pass
        
        @self.callback_query_handler(lambda x: True)
        def listenKeyboard(call: types.CallbackQuery):
            pass
        
    def activateAllHandlers(self):
        #Запуск обработчиков
        self.commandHandler()
        self.messageHandler()
        self.keyBoardHandler()
        self.adminHandler()
        
        #Уведомление админам
        [self.send_message(x, "Бот запущен") for x in self.botConfig.adminList]
        
        #Запуск бота
        self.infinity_polling()