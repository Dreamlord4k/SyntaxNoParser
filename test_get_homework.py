import requests
import config

student_id = config.STUDENT_ID # ЗАМЕНИ НА СВОЙ ID
url = f"https://dnevnik.egov66.ru/api/homeworkWidget?studentId={student_id}"

# 2. Вставь свой реальный токен (длинную строку символов)
# Это самый важный секрет!  
bearer_token = config.BEARER_TOKEN # ЗАМЕНИ НА СВОЙ ТОКЕН

# --- КОНЕЦ НАСТРОЙКИ ---


# 3. Формируем заголовки. Мы просто копируем их из cURL команды.
# Токен подставляется в нужные места автоматически.
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0',
    'Accept': 'application/json, text/plain, */*',
    'Authorization': f'Bearer {bearer_token}',
    'Connection': 'keep-alive',
    'Referer': 'https://dnevnik.egov66.ru/',
    'Cookie': f'Aiss2Auth=Bearer%20{bearer_token}'
}

print("Отправляю запрос на получение домашнего задания...")

# 4. Отправляем GET-запрос с нашими URL и заголовками
response = requests.get(url, headers=headers)

# 5. Проверяем, что запрос прошел успешно (код 200 OK)
if response.status_code == 200:
    # Выводим ответ от сервера в формате JSON
    # Это и есть наши данные о домашнем задании
    print("Успех! Данные получены:")
    # response.json() превращает текстовый ответ в удобный словарь Python
    homework_data = response.json()
    print(homework_data)
else:
    # Если что-то пошло не так, выводим код ошибки и текст ответа
    print(f"Ошибка! Код статуса: {response.status_code}")
    print(f"Ответ сервера: {response.text}")