from sqlalchemy import create_engine, Column, Integer, Text, Boolean, JSON, DateTime, ForeignKey, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from telebot import types
from datetime import datetime
from dataclasses import dataclass

@dataclass
class BkType:
    id: int
    user_id: int
    restaurant: str
    booking_date: str
    booking_time: str
    guests_count: str
    event_type: str = None
    has_animation: bool = False
    has_decorations: bool = False
    preferences: str = None
    created_at: datetime = None
    status: str = None
    manager_id: int = None
    manager_name: str = None
    rejection_reason: str = None
    completion_comment: str = None
    message_id: int = None
    amo_lead_id: str = None
    taken_at: datetime = None
    confirmed_at: datetime = None
    rejected_at: datetime = None
    completed_at: datetime = None
    cancelled_at: datetime = None

    @staticmethod
    def from_dict(data: dict):
        return BkType(
            id=data.get("id"),
            user_id=data.get("user_id"),
            restaurant=data.get("restaurant"),
            booking_date=data.get("booking_date"),
            booking_time=data.get("booking_time"),
            guests_count=data.get("guests_count"),
            event_type=data.get("event_type"),
            has_animation=data.get("has_animation", False),
            has_decorations=data.get("has_decorations", False),
            preferences=data.get("preferences"),
            created_at=data.get("created_at"),
            status=data.get("status"),
            manager_id=data.get("manager_id"),
            manager_name=data.get("manager_name"),
            rejection_reason=data.get("rejection_reason"),
            completion_comment=data.get("completion_comment"),
            message_id=data.get("message_id"),
            amo_lead_id=data.get("amo_lead_id"),
            taken_at=data.get("taken_at"),
            confirmed_at=data.get("confirmed_at"),
            rejected_at=data.get("rejected_at"),
            completed_at=data.get("completed_at"),
            cancelled_at=data.get("cancelled_at"),
        )

DATABASE_URL = f"sqlite:///db/db.sqlite3"

# Создание объекта Engine
engine = create_engine(DATABASE_URL)

# Создание базового класса для моделей
Base = declarative_base()

#Таблица для пользователей
class User(Base):
    __tablename__ = "user"
    id = Column(Integer, autoincrement=True, primary_key=True)
    username = Column(String(100), nullable=True, unique=True)
    chat_id = Column(String(50), nullable=True, unique=True)
    state = Column(String(50), nullable=True)
    name = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    selected_restaurant = Column(String(100), nullable=True)
    selected_date = Column(String(20), nullable=True)
    selected_time_period = Column(String(50), nullable=True)
    selected_guests = Column(String(50), nullable=True)
    event_type = Column(String(100), nullable=True)
    has_animation = Column(Boolean, nullable=True, default=False)
    has_decorations = Column(Boolean, nullable=True, default=False)
    preferences = Column(Text, nullable=True)
    # Поля для обратной связи
    feedback_genre = Column(Text, nullable=True)
    feedback_award = Column(Text, nullable=True)
    feedback_character = Column(Text, nullable=True)
    feedback_rating = Column(Integer, nullable=True)
    feedback_comment = Column(Text, nullable=True)
    bookings = relationship("Booking", back_populates="user", foreign_keys="Booking.user_id")
    feedbacks = relationship("Feedback", back_populates="user")

#Таблица для бронирований
class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, autoincrement=True, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.id'))
    restaurant = Column(String(100), nullable=False)
    booking_date = Column(String(20), nullable=False)
    booking_time = Column(String(50), nullable=False)
    guests_count = Column(String(50), nullable=False)
    event_type = Column(String(100), nullable=True)
    has_animation = Column(Boolean, nullable=True, default=False)
    has_decorations = Column(Boolean, nullable=True, default=False)
    preferences = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    
    # Новые поля для обработки заявок
    status = Column(String(50), nullable=False, default="new")  # new, in_progress, confirmed, rejected, completed, cancelled
    manager_id = Column(Integer, nullable=True)  # ID менеджера, взявшего заявку
    manager_name = Column(Text, nullable=True)  # ФИО менеджера
    rejection_reason = Column(Text, nullable=True)  # Причина отказа
    completion_comment = Column(Text, nullable=True)  # Комментарий при завершении
    message_id = Column(Integer, nullable=True)  # ID сообщения в группе менеджеров
    amo_lead_id = Column(String(50), nullable=True, unique=True)  # ID сделки в amoCRM

    # Новые поля для отслеживания времени на каждом этапе
    taken_at = Column(DateTime, nullable=True)     # Время, когда заявка была взята в работу
    confirmed_at = Column(DateTime, nullable=True) # Время, когда заявка была подтверждена
    rejected_at = Column(DateTime, nullable=True)  # Время, когда заявка была отклонена
    completed_at = Column(DateTime, nullable=True) # Время, когда мероприятие было проведено
    cancelled_at = Column(DateTime, nullable=True) # Время, когда заявка была отменена

    notified_in_group = Column(Boolean, nullable=False, default=False)  # Флаг отправки в группу менеджеров

    def get_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "restaurant": self.restaurant,
            "booking_date": self.booking_date,
            "booking_time": self.booking_time,
            "guests_count": self.guests_count,
            "event_type": self.event_type,
            "has_animation": self.has_animation,
            "has_decorations": self.has_decorations,
            "preferences": self.preferences,
            "created_at": self.created_at,
            "status": self.status,
            "manager_id": self.manager_id,
            "manager_name": self.manager_name,
            "rejection_reason": self.rejection_reason,
            "completion_comment": self.completion_comment,
            "message_id": self.message_id,
            "amo_lead_id": self.amo_lead_id,
            "taken_at": self.taken_at,
            "confirmed_at": self.confirmed_at,
            "rejected_at": self.rejected_at,
            "completed_at": self.completed_at,
            "cancelled_at": self.cancelled_at,
            "notified_in_group": self.notified_in_group,
        }

    user = relationship("User", back_populates="bookings")
    feedbacks = relationship("Feedback", back_populates="booking")
      
#Таблица для туров
class Tours(Base):
    __tablename__ = "tours"
    id = Column(Integer, autoincrement=True, primary_key=True)
    
#Таблица для бюджетов
class Budgets(Base):
    __tablename__ = "budgets"
    id = Column(Integer, autoincrement=True, primary_key=True)
  
#Таблица для событий  
class Events(Base):
    __tablename__ = "events"
    id = Column(Integer, autoincrement=True, primary_key=True)

# Таблица для менеджеров
class Manager(Base):
    __tablename__ = "managers"
    id = Column(Integer, autoincrement=True, primary_key=True)
    chat_id = Column(String(50), nullable=False, unique=True)
    full_name = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    amo_id = Column(Text)

class Feedback(Base):
    __tablename__ = "feedback"
    id = Column(Integer, autoincrement=True, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.id'))
    booking_id = Column(Integer, ForeignKey('bookings.id'), nullable=True)  # Связь с заявкой
    genre = Column(Text, nullable=False)
    award = Column(Text, nullable=False)
    character_type = Column(Text, nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)  # Добавляем поле для комментария
    created_at = Column(DateTime, nullable=False)
    user = relationship("User", back_populates="feedbacks")
    booking = relationship("Booking", back_populates="feedbacks")

def authUser(message: types.Message):
    #Объект бд
    session = sessionmaker()(bind=engine)
    
    # Сначала проверяем, является ли пользователь менеджером
    manager = session.query(Manager).filter(Manager.chat_id == str(message.chat.id)).first()
    if manager:
        # Если это менеджер, создаем пользователя с пустым состоянием
        user = session.query(User).filter(User.chat_id == message.chat.id).first()
        if not user:
            user = User(
                chat_id=message.chat.id,
                username=message.from_user.username,
                state=None
            )
            session.add(user)
            session.commit()
        session.close()
        return True
    
    #Получаем всех пользователей
    allUsers = session.query(User).all()
    user = session.query(User).filter(User.chat_id == message.chat.id).first()
    
    #Если нет добавляем
    if not user:
        session.add(User(
            chat_id=message.chat.id,
            username=message.from_user.username,
            state="waiting_name"
        ))
        
        session.commit()
        session.close()
        return False
    else:
        session.commit()
        session.close()  
        return True 
        
def get_user_data(chat_id: int):
    """Получение данных пользователя"""
    print(f"=== Получение данных пользователя ===")
    print(f"chat_id: {chat_id}")
    
    session = sessionmaker()(bind=engine)
    try:
        user = session.query(User).filter(User.chat_id == str(chat_id)).first()
        print(f"Найден пользователь: {user is not None}")
        
        if user:
            print(f"Данные пользователя: {user.__dict__}")
            # Преобразуем объект в словарь, исключая служебные поля SQLAlchemy
            user_data = {
                'state': user.state,
                'name': user.name,
                'phone': user.phone,
                'selected_restaurant': user.selected_restaurant,
                'selected_date': user.selected_date,
                'selected_time_period': user.selected_time_period,
                'selected_guests': user.selected_guests,
                'event_type': user.event_type,
                'has_animation': user.has_animation,
                'has_decorations': user.has_decorations,
                'preferences': user.preferences,
            }
            print(f"Возвращаемые данные: {user_data}")
            return user_data
        return None
    except Exception as e:
        print(f"Ошибка при получении данных пользователя: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None
    finally:
        session.close()

def save_user_data(chat_id, user_data):
    """Сохранение данных пользователя"""
    print(f"=== Сохранение данных пользователя ===")
    print(f"chat_id: {chat_id}")
    print(f"user_data: {user_data}")
    
    session = sessionmaker()(bind=engine)
    try:
        # Проверяем существование пользователя
        user = session.query(User).filter(User.chat_id == str(chat_id)).first()
        print(f"Найден пользователь: {user is not None}")
        
        if not user:
            print("Создаем нового пользователя")
            user = User(chat_id=str(chat_id))
            session.add(user)
        
        # Обновляем поля пользователя
        for key, value in user_data.items():
            print(f"Обновляем поле {key} = {value}")
            setattr(user, key, value)
        
        # Сохраняем изменения
        session.commit()
        print("Данные сохранены")
        
        # Проверяем сохраненные данные
        saved_user = session.query(User).filter(User.chat_id == str(chat_id)).first()
        print(f"Проверка сохраненных данных: {saved_user.__dict__}")
        
    except Exception as e:
        print(f"Ошибка при сохранении данных: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        session.rollback()
        raise
    finally:
        session.close()

def save_booking(chat_id: int, booking_data: dict):
    session = sessionmaker()(bind=engine)
    user = session.query(User).filter(User.chat_id == chat_id).first()
    
    print(f"Сохраняем бронирование: {booking_data}")  # Отладочный вывод
    
    if user and all([
        booking_data.get('selected_restaurant'),
        booking_data.get('selected_date'),
        booking_data.get('selected_time_period'),
        booking_data.get('selected_guests')
    ]):
        try:
            booking = Booking(
                user_id=user.id,
                restaurant=booking_data['selected_restaurant'],
                booking_date=booking_data['selected_date'],
                booking_time=booking_data['selected_time_period'],
                guests_count=booking_data['selected_guests'],
                event_type=booking_data.get('event_type'),
                has_animation=booking_data.get('has_animation'),
                has_decorations=booking_data.get('has_decorations'),
                preferences=booking_data.get('preferences'),
                created_at=datetime.now()
            )
            session.add(booking)
            session.commit()
            print(f"Бронирование успешно сохранено: {booking_data}")  # Отладочный вывод
        except Exception as e:
            print(f"Ошибка при сохранении бронирования: {e}")  # Отладочный вывод
            session.rollback()
    else:
        print(f"Не удалось сохранить бронирование: отсутствуют обязательные поля")  # Отладочный вывод
    session.close()

def getAllBooking():
    session = sessionmaker()(bind=engine)
    bookings = session.query(Booking).all()
    data = [x.get_dict() for x in bookings]
    session.close()
    return data

def changeBookingMsgId(bid, msgId):
    session = sessionmaker()(bind=engine)
    booking = session.query(Booking).filter_by(id = bid).first()
    booking.message_id = msgId
    session.commit()
    session.close()

def changeBookingStatus(bid, status):
    session = sessionmaker()(bind=engine)
    booking = session.query(Booking).filter_by(id = bid).first()
    booking.status = status
    session.commit()
    session.close()

def managerById(mid):
    session = sessionmaker()(bind=engine)
    m = session.query(Manager).filter_by(amo_id = mid).first()
    name = m.full_name if m else "Не назначен"
    session.close() 
    return name



        
Base.metadata.create_all(engine)

    

