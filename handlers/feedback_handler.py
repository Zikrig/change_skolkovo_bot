from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import Database
from config import Config
import logging

# Настройка логирования
logger = logging.getLogger(__name__)

class FeedbackStates(StatesGroup):
    waiting_for_genre = State()
    waiting_for_award = State()
    waiting_for_character = State()
    waiting_for_rating = State()

def get_feedback_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для обратной связи"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("Начать опрос", callback_data="feedback_start")
    )
    return keyboard

def get_genre_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора жанра"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    genres = ["Комедия", "Драма", "Боевик", "Фантастика", "Ужасы", "Мелодрама"]
    buttons = [InlineKeyboardButton(genre, callback_data=f"feedback_genre_{genre}") for genre in genres]
    keyboard.add(*buttons)
    return keyboard

def get_award_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора награды"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    awards = ["Оскар", "Золотой глобус", "BAFTA", "Каннский фестиваль", "Венецианский фестиваль"]
    buttons = [InlineKeyboardButton(award, callback_data=f"feedback_award_{award}") for award in awards]
    keyboard.add(*buttons)
    return keyboard

def get_character_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для выбора персонажа"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    characters = ["Главный герой", "Антагонист", "Второстепенный персонаж", "Эпизодический персонаж"]
    buttons = [InlineKeyboardButton(char, callback_data=f"feedback_character_{char}") for char in characters]
    keyboard.add(*buttons)
    return keyboard

def get_rating_keyboard() -> InlineKeyboardMarkup:
    """Создает клавиатуру для оценки"""
    keyboard = InlineKeyboardMarkup(row_width=5)
    ratings = ["1", "2", "3", "4", "5"]
    buttons = [InlineKeyboardButton(rating, callback_data=f"feedback_rating_{rating}") for rating in ratings]
    keyboard.add(*buttons)
    return keyboard

async def handle_feedback_start(self, call: types.CallbackQuery):
    """Обработчик начала опроса обратной связи"""
    try:
        await call.message.edit_text(
            "Выберите жанр фильма:",
            reply_markup=get_genre_keyboard()
        )
        await FeedbackStates.waiting_for_genre.set()
    except Exception as e:
        logger.error(f"Ошибка при начале опроса: {e}")
        await call.message.answer("Произошла ошибка. Попробуйте позже.")

async def handle_feedback_genre(self, call: types.CallbackQuery, state: FSMContext):
    """Обработчик выбора жанра"""
    try:
        genre = call.data.split('_')[2]
        async with state.proxy() as data:
            data['genre'] = genre
            
        await call.message.edit_text(
            "Выберите награду фильма:",
            reply_markup=get_award_keyboard()
        )
        await FeedbackStates.waiting_for_award.set()
    except Exception as e:
        logger.error(f"Ошибка при выборе жанра: {e}")
        await call.message.answer("Произошла ошибка. Попробуйте позже.")

async def handle_feedback_award(self, call: types.CallbackQuery, state: FSMContext):
    """Обработчик выбора награды"""
    try:
        award = call.data.split('_')[2]
        async with state.proxy() as data:
            data['award'] = award
            
        await call.message.edit_text(
            "Выберите тип персонажа:",
            reply_markup=get_character_keyboard()
        )
        await FeedbackStates.waiting_for_character.set()
    except Exception as e:
        logger.error(f"Ошибка при выборе награды: {e}")
        await call.message.answer("Произошла ошибка. Попробуйте позже.")

async def handle_feedback_character(self, call: types.CallbackQuery, state: FSMContext):
    """Обработчик выбора персонажа"""
    try:
        character = call.data.split('_')[2]
        async with state.proxy() as data:
            data['character'] = character
            
        await call.message.edit_text(
            "Оцените фильм по шкале от 1 до 5:",
            reply_markup=get_rating_keyboard()
        )
        await FeedbackStates.waiting_for_rating.set()
    except Exception as e:
        logger.error(f"Ошибка при выборе персонажа: {e}")
        await call.message.answer("Произошла ошибка. Попробуйте позже.")

async def handle_feedback_rating(self, call: types.CallbackQuery, state: FSMContext):
    """Обработчик оценки фильма"""
    try:
        rating = call.data.split('_')[2]
        async with state.proxy() as data:
            data['rating'] = rating
            
            # Сохраняем обратную связь в базу данных
            db = Database()
            await db.save_feedback(
                user_id=call.from_user.id,
                genre=data['genre'],
                award=data['award'],
                character=data['character'],
                rating=int(rating)
            )
            
        await call.message.edit_text(
            "Спасибо за вашу обратную связь! Ваше мнение очень важно для нас."
        )
        await state.finish()
    except Exception as e:
        logger.error(f"Ошибка при сохранении оценки: {e}")
        await call.message.answer("Произошла ошибка при сохранении вашей оценки. Попробуйте позже.") 