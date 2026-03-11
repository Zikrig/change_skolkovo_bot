from amomodule import AmoModule
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_smoke_create_lead():
    """Ручной smoke-test создания сделки через актуальный AmoModule."""
    amocrm = AmoModule()

    field_values = {
        "Площадка": "Ресторан Forum",
        "Дата и время": "2026-03-15T19:00:00+03:00",
        "День недели": "Воскресенье",
        "Кол-во гостей": 10,
        "Услуги": ["Анимация"],
        "Комментарий": "Тестовая сделка из smoke-скрипта",
    }

    try:
        lead_id = amocrm.createLeads(
            contact_name="Smoke Test",
            phone="+79990000000",
            lead_name="Smoke test lead",
            field_values=field_values,
        )
        print(f"Сделка успешно создана, ID: {lead_id}")
    except Exception as e:
        print(f"Ошибка при создании сделки: {str(e)}")

if __name__ == '__main__':
    run_smoke_create_lead()