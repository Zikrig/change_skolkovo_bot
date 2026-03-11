from datetime import datetime
import logging

from flask import Blueprint, jsonify, request
from sqlalchemy.orm import sessionmaker

from db import Booking, engine

# Настраиваем логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

webhooks = Blueprint('webhooks', __name__)

# Маппинг статусов amoCRM в статусы бота/БД.
# Здесь используем те же ID, что и в текущей интеграции через polling.
AMO_STATUS_TO_BOT_STATUS = {
    "51290329": "new",
    "51290332": "in_progress",
    "51291682": "in_progress",
    "51291685": "confirmed",
    "51290338": "confirmed",
    "51291691": "confirmed",
    "51291694": "confirmed",
    "51293080": "in_progress",
    "51291697": "confirmed",
    "51292999": "completed",
    "142": "completed",
    "143": "closed",
}


def _extract_status_event():
    """Достаёт lead_id и status_id из JSON или form-data webhook от amoCRM."""
    payload = request.get_json(silent=True)
    if isinstance(payload, dict):
        status_items = payload.get("leads", {}).get("status") or []
        if status_items:
            lead_data = status_items[0]
            return lead_data.get("id"), lead_data.get("status_id"), payload

    form_data = request.form
    if form_data:
        lead_id = form_data.get("leads[status][0][id]")
        status_id = form_data.get("leads[status][0][status_id]")
        if lead_id and status_id:
            return lead_id, status_id, form_data.to_dict(flat=False)

    return None, None, payload or {}


def _apply_booking_status(booking, bot_status):
    """Обновляет статус заявки и временные метки этапов."""
    now = datetime.now()
    booking.status = bot_status

    if bot_status == "in_progress" and booking.taken_at is None:
        booking.taken_at = now
    elif bot_status == "confirmed" and booking.confirmed_at is None:
        booking.confirmed_at = now
    elif bot_status == "completed":
        booking.completed_at = now
    elif bot_status == "closed":
        booking.cancelled_at = now

@webhooks.route('/amocrm', methods=['POST'])
def handle_amocrm_webhook():
    """Обработчик вебхуков от amoCRM"""
    try:
        lead_id, new_status_id, payload = _extract_status_event()
        logger.info(f"Получен вебхук от amoCRM: {payload}")

        if not lead_id or not new_status_id:
            logger.error("Отсутствует событие изменения статуса сделки")
            return jsonify({"error": "Missing lead status event"}), 400

        bot_status = AMO_STATUS_TO_BOT_STATUS.get(str(new_status_id))
        if not bot_status:
            logger.error(f"Неизвестный статус amoCRM: {new_status_id}")
            return jsonify({"error": "Unknown status"}), 400

        session = sessionmaker()(bind=engine)
        try:
            booking = session.query(Booking).filter(Booking.amo_lead_id == str(lead_id)).first()
            if not booking:
                logger.warning(f"Заявка с amo_lead_id {lead_id} не найдена")
                return jsonify({"status": "ignored", "reason": "booking not found"}), 200

            _apply_booking_status(booking, bot_status)
            session.commit()
            logger.info(f"Обновлен статус заявки {booking.id} на {bot_status}")
        finally:
            session.close()

        return jsonify({"status": "success"}), 200

    except Exception as e:
        logger.error(f"Ошибка при обработке вебхука: {str(e)}")
        return jsonify({"error": str(e)}), 500 