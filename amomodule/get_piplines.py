import requests
from amomodule import AmoModule

# 🔹 Воронка: Воронка (ID: 5867968)
#    └─ Статус: Неразобранное (ID: 51290326)
#    └─ Статус: Новая заявка (ID: 51290329)
#    └─ Статус: Озвучено предложение (ID: 51290332)
#    └─ Статус: Отправлена смета (ID: 51291682)
#    └─ Статус: Согласовали смету/в работе (ID: 51291685)
#    └─ Статус: Согласование договора (ID: 51290338)
#    └─ Статус: Договор подписан (ID: 51291691)
#    └─ Статус: Внесена предоплата (ID: 51291694)
#    └─ Статус: Смета отправлена по подразделениям (ID: 51293080)
#    └─ Статус: В работе (ID: 51291697)
#    └─ Статус: Мероприятие проведено/ждем деньги (ID: 51292999)
#    └─ Статус: Мероприятие проведно/100% оплата (ID: 142)
#    └─ Статус: Закрыто и не реализовано (ID: 143)

def getPipelines():
    amo = AmoModule()
    access_token = amo.tokens["access_token"]
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    url = f"https://{amo.subdomain}.amocrm.ru/api/v4/leads/pipelines"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def getPiplines():
    data = getPipelines()
    pipelines = data["_embedded"]["pipelines"]

    if not pipelines:
        print("❌ Воронки не найдены. Проверь доступы.")
        return None

    print("📋 Найденные воронки и статусы:")

    # Возьмём первую воронку и первый статус
    selected_pipeline_id = None
    selected_status_id = None

    for pipeline in pipelines:
        print(f"\n🔹 Воронка: {pipeline['name']} (ID: {pipeline['id']})")
        for status in pipeline["_embedded"]["statuses"]:
            print(f"   └─ Статус: {status['name']} (ID: {status['id']})")

        if selected_pipeline_id is None and pipeline["_embedded"]["statuses"]:
            selected_pipeline_id = pipeline["id"]
            selected_status_id = pipeline["_embedded"]["statuses"][0]["id"]

    # Выведем переменные для копирования
    if selected_pipeline_id and selected_status_id:
        print("\n✅ Используй эти значения в своём коде:\n")
        print(f"PIPELINE_ID = {selected_pipeline_id}")
        print(f"STATUS_ID   = {selected_status_id}")
    else:
        print("❌ Не удалось выбрать pipeline и status ID")
