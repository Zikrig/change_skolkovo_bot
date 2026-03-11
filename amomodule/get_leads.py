import requests
from amomodule.config import *

def getLeads(access_token):
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    url = f"https://{SUBDOMAIN}.amocrm.ru/api/v4/leads"

    params = {
        "page": 1,
        "limit": 250  # максимум, что разрешает amoCRM
    }

    l = {}
    while True:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        for lead in data["_embedded"]["leads"]:
            l[str(lead['id'])] = [str(lead['status_id']), lead['account_id']]
        # Проверяем, есть ли следующая страница
        if "_links" in data and "next" in data["_links"]:
            params["page"] += 1
        else:
            break
    return l