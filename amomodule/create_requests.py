import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import requests
import json
from amomodule.config import *

def get_enum_values(access_token=None, subdomain=None):
    """Получает enum значения из AmoCRM для обновления карты"""
    try:
        # Всегда получаем актуальный токен из файла
        token, _ = load_tokens()
        subd = subdomain or SUBDOMAIN
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        response = requests.get(f"https://{subd}.amocrm.ru/api/v4/leads/custom_fields", headers=headers)
        response.raise_for_status()
        fields = response.json()["_embedded"]["custom_fields"]
        print("=== Доступные поля в AmoCRM ===")
        for field in fields:
            if field.get("type") in ["enum", "multi_enum"]:
                print(f"Поле: {field['name']} (ID: {field['id']}, Тип: {field['type']})")
                if "enums" in field:
                    for enum in field["enums"]:
                        print(f"  - {enum['value']}: {enum['id']}")
                print()
        return fields
    except Exception as e:
        print(f"Ошибка при получении enum значений: {e}")
        if 'response' in locals():
            print(f"[DEBUG] Ответ AmoCRM: {response.status_code} {response.text}")
        return None

# Карта текстовых значений → enum_id
ENUM_MAP = {
    'Тип мероприятия': {
        'Банкет/бронь стола': 295825,
        'Фуршет': 295827,
        'Закрытие зала/перголы': 295953,
        'Закрытие кафе/ресторана': 295955,
        'Кейтеринг': 1792747
    },
    'Площадка': {
        'Кафе The Rink': 295993,
        'Ресторан Forum': 295995,
        'Ресторан Библиотека': 295997,
        'Кафе Переделкино': 296193,
        'Marta\'s Deli': 1788923
    },
    'Тип оплаты': {
        'Наличные': 296249,
        'Безнал': 296251,
        'По счету': 296253
    },
    'Тип предоплаты': {
        'Наличные': 296259,
        'Безнал': 296261,
        'По счету': 296263
    },
    'Услуги': {
        'Алкоголь': 296019,
        'Декор': 296021,
        'Анимация': 296023,
        'Десерты': 296119,
        'Отказался от допов': 297209
    },
    'День недели': {
        'Понедельник': 296409,
        'Вторник': 296411,
        'Среда': 296413,
        'Четверг': 296415,
        'Пятница': 296417,
        'Суббота': 296419,
        'Воскресенье': 296421
    }
}

# Поля: имя → (ID, тип)
FIELD_IDS = {
    'Предоплата': (649345, 'text'),
    'Тип предоплаты': (650497, 'enum'),
    'Тип оплаты': (650493, 'enum'),
    'Площадка': (649933, 'multi_enum'),
    'Стол': (650555, 'text'),
    'Тип мероприятия': (649449, 'multi_enum'),
    'Дата и время': (649873, 'datetime'),
    'День недели': (650761, 'multi_enum'),
    'Кол-во гостей': (649457, 'numeric'),
    'Услуги': (649983, 'multi_enum'),
    'Комментарий': (650285, 'text')
}


def map_enum(field, values):
    result = []
    for val in values:
        enum_id = ENUM_MAP.get(field, {}).get(val)
        if enum_id:
            result.append({'enum_id': enum_id})
        else:
            print(f"❌ Не найден enum_id для значения '{val}' поля '{field}'")
    return result


def createLeads(contact_name, phone, lead_name, field_values: dict, access_token=None, subdomain=None):
    pipeline_id = PIPELINE_ID
    status_id = STATUS_ID
    subd = subdomain or SUBDOMAIN
    token = access_token or ACCESS_TOKEN
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    field_values["Тип мероприятия"] = ["Банкет/бронь стола"]
    # 1. Создание контакта
    contact_data = [
        {
            "name": contact_name,
            "custom_fields_values": [
                {
                    "field_id": 646967,  # Телефон
                    "values": [{"value": phone, "enum_id": 294791}]
                }
            ]
        }
    ]
    contact_resp = requests.post(
        f"https://{subd}.amocrm.ru/api/v4/contacts",
        headers=headers,
        data=json.dumps(contact_data)
    )
    contact_resp.raise_for_status()
    contact_id = contact_resp.json()["_embedded"]["contacts"][0]["id"]
    print(f"✅ Контакт создан: ID = {contact_id}")
    # 2. Подготовка полей сделки
    custom_fields = []
    for field_name, value in field_values.items():
        field_id, field_type = FIELD_IDS.get(field_name, (None, None))
        if not field_id:
            print(f"⚠️ Пропущено неизвестное поле: {field_name}")
            continue
        if field_type == 'text':
            custom_fields.append({"field_id": field_id, "values": [{"value": value}]})
        elif field_type == 'numeric':
            try:
                custom_fields.append({"field_id": field_id, "values": [{"value": int(value)}]})
            except ValueError:
                print(f"❌ Неверное значение для поля {field_name}: {value}")
        elif field_type == 'datetime':
            custom_fields.append({"field_id": field_id, "values": [{"value": value}]})
        elif field_type == 'enum':
            mapped = map_enum(field_name, [value])
            if mapped:
                custom_fields.append({"field_id": field_id, "values": mapped})
        elif field_type == 'multi_enum':
            values = value if isinstance(value, list) else [value]
            mapped = map_enum(field_name, values)
            if mapped:
                custom_fields.append({"field_id": field_id, "values": mapped})
    # 3. Создание сделки
    lead_data = [
        {
            "name": lead_name,
            "pipeline_id": pipeline_id,
            "status_id": status_id,
            "price": 0,
            "custom_fields_values": custom_fields,
            "_embedded": {
                "contacts": [{"id": contact_id}]
            }
        }
    ]
    print("📦 Отправляемые данные в сделку:")
    print(json.dumps(lead_data, indent=2, ensure_ascii=False))
    lead_resp = requests.post(
        f"https://{subd}.amocrm.ru/api/v4/leads",
        headers=headers,
        data=json.dumps(lead_data)
    )
    print("📬 Ответ AmoCRM:")
    print(lead_resp.status_code)
    print(lead_resp.text)
    lead_resp.raise_for_status()
    lead_id = lead_resp.json()["_embedded"]["leads"][0]["id"]
    print(f"✅ Сделка создана: ID = {lead_id}")
    return lead_id


# 👇 Пример использования
if __name__ == "__main__":
    # Получаем enum значения из AmoCRM
    print("Получение enum значений из AmoCRM...")
    get_enum_values()
    
    # Создание тестовой сделки
    # createLeads(
    #     contact_name="Алексей Иванов",
    #     phone="+79995554433",
    #     lead_name="Бронь на 6 июля",
    #     field_values={
    #         "Площадка": "Кафе The Rink",
    #         "Дата и время": "2025-07-06T17:30:00+03:00",
    #         "День недели": "Воскресенье",
    #         "Кол-во гостей": 30,
    #         "Услуги": ["Декор", "Десерты"],
    #         "Комментарий": "Забронировал заранее"
    #     }
    # )
