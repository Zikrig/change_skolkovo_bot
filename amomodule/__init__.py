from threading import Thread
from time import sleep
from amomodule.create_requests import createLeads as cr
from amomodule.get_leads import getLeads as gl
from amomodule.authorize import refresh_tokens
from amomodule.config import *
from amomodule.config import load_tokens
import os
import json
import time
import requests

class AmoModule():
    def __init__(self):
        self.subdomain = "organicskolkovo"  # Замените на ваш реальный поддомен amoCRM
        #Скрытые поля
        self._listLeads = {}
        
        #Загрузка json
        if os.path.exists("amomodule/tokens.json"):
            with open("amomodule/tokens.json", 'r') as file:
                self.tokens = json.loads(file.read())
                
            ACCESS_TOKEN = self.tokens["access_token"]
            REFRESH_TOKEN = self.tokens["refresh_token"]
        else:
            with open("amomodule/tokens.json", 'w') as file:
                file.write(json.dumps({
                    "access_token": ACCESS_TOKEN,
                    "refresh_token": REFRESH_TOKEN
                }))
    
    def createLeads(self, contact_name: str, phone: str, lead_name: str, field_values: dict = None) -> str:
        """
        Создает сделку в AmoCRM с контактом и полями
        
        Args:
            contact_name: Имя контакта
            phone: Телефон контакта
            lead_name: Название сделки
            field_values: Словарь с полями сделки (опционально)
        
        Returns:
            ID созданной сделки
        """
        access_token, _ = load_tokens()
        
        # Если field_values не передан, создаем базовый набор полей
        if field_values is None:
            field_values = {}
        
        try:
            task = cr(contact_name, phone, lead_name, field_values, access_token=access_token)
        except Exception as e:
            if "401" in str(e):
                print("401 Unauthorized при создании сделки, пробую обновить токен...")
                self._updateTokens()
                access_token, _ = load_tokens()
                task = cr(contact_name, phone, lead_name, field_values, access_token=access_token)
            else:
                raise
        task = str(task)
        self._listLeads[task] = "Редактируется пользователем"
        # Активация сделки: добавляем примечание
        try:
            self.activate_lead(task)
        except Exception as e:
            print(f"Ошибка при активации сделки {task}: {e}")
        # Ждём появления сделки в amoCRM
        for i in range(30):
            leads = self.getAllLeads()
            print(f"Попытка {i+1}: task (созданный ID) = {task}")
            print("Все ID сделок из getAllLeads:", list(leads.keys()))
            print(f"Текущее значение self._listLeads[{task!r}]: {self._listLeads.get(task)}")
            if task in leads and isinstance(leads[task], list):
                print(f"Сделка {task} найдена в getAllLeads и стала активной!")
                return task
            time.sleep(1)
        print(f"Сделка {task} так и не стала активной в amoCRM! Последнее значение: {self._listLeads.get(task)}")
        raise Exception(f"Сделка {task} не появилась в amoCRM как активная!")
    
    def getLeadStatus(self, idLead: str) -> str:
        self.getAllLeads()
        return self._listLeads[idLead]
        
    def getAllLeads(self) -> str:
        try:
            access_token, _ = load_tokens()
            leads = gl(access_token)
        except Exception as e:
            print(f"Ошибка получения лидов: {e}, пробую обновить токен...")
            self._updateTokens()
            access_token, _ = load_tokens()
            leads = gl(access_token)
        # Приводим все ключи к строке
        self._listLeads = {str(l): leads[l] for l in leads}
        return self._listLeads
    
    def getLeadsList(self):
        return self._listLeads
    
    def _updateTokens(self):
        try:
            _, refresh_token = load_tokens()
            data = refresh_tokens(
                refresh_token,
                SUBDOMAIN,
                CLIENT_ID,
                CLIENT_SECRET,
                REDIRECT_URI
            )
            
        except:
            raise Exception("Ошибка авторизации")
        
        with open("amomodule/tokens.json", 'w') as file:
            file.write(json.dumps({
                "access_token": data["access_token"],
                "refresh_token": data["refresh_token"]
            }))

    def activate_lead(self, lead_id):
        # Получаем актуальный access_token из self.tokens
        access_token, _ = load_tokens()
        url = f"https://{self.subdomain}.amocrm.ru/api/v4/leads/{lead_id}/notes"
        headers = {"Authorization": f"Bearer {access_token}"}
        data = [{"note_type": "common", "params": {"text": "Автоматическая активация"}}]
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 401:
            print("401 Unauthorized при активации сделки, пробую обновить токен...")
            self._updateTokens()
            access_token, _ = load_tokens()
            headers = {"Authorization": f"Bearer {access_token}"}
            response = requests.post(url, json=data, headers=headers)
        print(f"activate_lead: {response.status_code} {response.text}")