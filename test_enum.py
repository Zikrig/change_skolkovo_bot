import requests
import json
from amomodule.config import *

headers = {
    'Authorization': f'Bearer {ACCESS_TOKEN}',
    'Content-Type': 'application/json'
}

def get_enum_values():
    """Получает enum значения из AmoCRM для обновления карты"""
    try:
        print(f"Запрос к: https://{SUBDOMAIN}.amocrm.ru/api/v4/leads/custom_fields")
        print(f"Headers: {headers}")
        
        response = requests.get(f"https://{SUBDOMAIN}.amocrm.ru/api/v4/leads/custom_fields", headers=headers)
        print(f"Status code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Ошибка: {response.text}")
            return None
            
        data = response.json()
        print(f"Ответ получен, структура: {list(data.keys())}")
        
        if "_embedded" in data and "custom_fields" in data["_embedded"]:
            fields = data["_embedded"]["custom_fields"]
            print(f"Найдено полей: {len(fields)}")
            
            print("\n=== Доступные поля в AmoCRM ===")
            for field in fields:
                print(f"Поле: {field['name']} (ID: {field['id']}, Тип: {field['type']})")
                if field.get("type") in ["enum", "multi_enum"]:
                    print(f"  -> ENUM поле: {field['name']}")
                    if "enums" in field:
                        for enum in field["enums"]:
                            print(f"    - {enum['value']}: {enum['id']}")
                    print()
                elif "Площадка" in field['name'] or "площадка" in field['name'].lower():
                    print(f"  -> НАЙДЕНО ПОЛЕ ПЛОЩАДКА: {field['name']}")
                    print(f"  -> Тип: {field['type']}")
                    if "enums" in field:
                        print(f"  -> Enum значения:")
                        for enum in field["enums"]:
                            print(f"    - {enum['value']}: {enum['id']}")
                    print()
            
            return fields
        else:
            print("Структура ответа не содержит _embedded.custom_fields")
            print(f"Полный ответ: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return None
            
    except Exception as e:
        print(f"Ошибка при получении enum значений: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None

if __name__ == "__main__":
    print("Получение enum значений из AmoCRM...")
    get_enum_values() 
    get_enum_values() 