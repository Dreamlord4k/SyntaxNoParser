from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import config
import pyotp
import time

LOGIN_BUTTON_FIRST = "//button[contains(text(),'Войти через Госуслуги')]"
LOGIN_BUTTON_SECOND = "//button[@class='plain-button plain-button_wide']"
CODE2FA = "//span[1]//input[1]"

def get_fresh_token():
    """
    Запускает браузер, авторизуется на Госуслугах и возвращает свежий токен.
    Использует "умные" ожидания WebDriverWait.
    """
    print("Начинаю процесс получения нового токена...")
    options = webdriver.ChromeOptions()
    options.add_argument('--headless') # Можно будет включить для фонового режима
    options.add_argument("--disable-gpu")
    options.add_argument('--window-size=1920,1080')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36')
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    
    # Устанавливаем максимальное время ожидания для всех операций
    wait = WebDriverWait(driver, 30) 

    try:
        driver.get("https://dnevnik.egov66.ru/")
        print("Главная страница открыта.")

        # Ждем, пока кнопка "Войти" станет кликабельной, и нажимаем
        # --- ТВОЯ ЗАДАЧА: НАЙТИ ПРАВИЛЬНЫЙ XPATH ---
        login_button = wait.until(EC.element_to_be_clickable((By.XPATH, LOGIN_BUTTON_FIRST)))
        login_button.click()
        print("Перехожу на страницу Госуслуг.")

        try:
        # Ждем появления поля для логина и вводим логин
        # --- ТВОЯ ЗАДАЧА: ПРОВЕРИТЬ ID ПОЛЯ ---
            login_field = wait.until(EC.presence_of_element_located((By.ID, 'login')))
            login_field.send_keys(config.GOSUSLUGI_LOGIN)
            print("Логин введен.")
        except: 
            print('логин не нужен')
        # Вводим пароль
        # --- ТВОЯ ЗАДАЧА: ПРОВЕРИТЬ ID ПОЛЯ ---
        password_field = driver.find_element(By.ID, 'password')
        password_field.send_keys(config.GOSUSLUGI_PASSWORD)
        print("Пароль введен.")

        # Нажимаем "Войти"
        # --- ТВОЯ ЗАДАЧА: НАЙТИ ПРАВИЛЬНЫЙ XPATH ---
        submit_button = driver.find_element(By.XPATH, LOGIN_BUTTON_SECOND)
        submit_button.click()
        print("Форма входа отправлена.")

        # --- БЛОК ДЛЯ 2FA ---
        try:
            # Ждем появления поля для ввода TOTP-кода
            # --- ТВОЯ ЗАДАЧА: ПРОВЕРИТЬ ID ПОЛЯ ---
            code_field = wait.until(EC.presence_of_element_located((By.XPATH, CODE2FA)))
            totp = pyotp.TOTP(config.TOTP_SECRET_KEY)
            verification_code = totp.now()
            print(f"Сгенерирован код 2FA: {verification_code}")
            
            code_field.send_keys(verification_code)
            print("Код 2FA введен.")
            
        except Exception:
            print("Страница ввода 2FA не появилась, пропускаю шаг.")
        
        try:
            # Даем окну до 5 секунд, чтобы появиться. Если не появится - идем дальше.
            skip_button_wait = WebDriverWait(driver, 5)
            # Ищем кнопку по тексту ссылки "Пропустить" - это самый надежный способ
            skip_button = skip_button_wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Пропустить')]")))
            skip_button.click()
            print("Нажал 'Пропустить' на окне с QR-кодом.")
        except Exception:
            # Если за 5 секунд кнопка не нашлась, значит, окна и не было. Это нормально.
            print("Промежуточное окно с QR-кодом не появилось, продолжаю.")

        # Ждем, пока URL не изменится обратно на dnevnik.egov66.ru (признак успешного входа)
        wait.until(EC.url_contains('dnevnik.egov66.ru'))
        print("Успешно вернулся на сайт дневника после авторизации.")

        max_retries = 10
        login_successful = False
        for attempt in range(max_retries):
            print(f"Попытка {attempt + 1}/{max_retries}: Проверяю, загрузилась ли страница...")
            try:
                # Пытаемся найти наш "якорь" с коротким ожиданием
                short_wait = WebDriverWait(driver, 5)
                # --- ТВОЯ ЗАДАЧА: НАЙТИ И ВСТАВИТЬ ПРАВИЛЬНЫЙ XPATH "ЯКОРЯ" ---
                short_wait.until(EC.presence_of_element_located((By.XPATH, "//a[contains(text(),'Оценки')]")))
                
                print("Успех! Страница дневника полностью загружена.")
                login_successful = True
                break # Выходим из цикла, если все хорошо

            except Exception:
                # "Якорь" не найден. Возможно, это страница с ошибкой.
                print("Нормальная страница не загрузилась. Ищу кнопку 'Перезагрузить'.")
                try:
                    # Ищем кнопку перезагрузки по ее тексту
                    reload_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Перезагрузить страницу')]")
                    print("Найдена страница 'Что-то пошло не так'. Нажимаю 'Перезагрузить'...")
                    reload_button.click()
                    # После клика остаемся в цикле и идем на следующую попытку
                except Exception:
                    # Если не нашли ни якоря, ни кнопки перезагрузки - что-то совсем не так
                    print("Неизвестная страница. Не могу найти ни 'якорь', ни кнопку перезагрузки.")
                    # Сделаем скриншот, чтобы посмотреть, что это
                    driver.save_screenshot('unknown_page_error.png')
                    break # Выходим из цикла, так как дальше делать нечего

        if login_successful:
            time.sleep(2)
            # Извлекаем токен
            print("Пытаюсь извлечь токен из localStorage...")
            token = driver.execute_script("return window.localStorage.getItem('Auth__token');")
            
            if token:
                clean_token = token.replace('"', '').replace('Bearer ', '')
                print("Токен успешно извлечен!")
                return clean_token
            else:
                print("ПРЕДУПРЕЖДЕНИЕ: не удалось найти токен в localStorage.")
                return None

    except Exception as e:
        print(f"\nошибка: Произошла ошибка во время авторизации: {e}")
        # Сделаем скриншот в момент ошибки, это очень поможет в отладке!
        driver.save_screenshot('error_screenshot.png')
        print("Скриншот ошибки сохранен в 'error_screenshot.png'")
        return None
    finally:
        driver.quit()
        print("Браузер закрыт.")

if __name__ == '__main__':
    new_token = get_fresh_token()
    if new_token:
        print(f"\nПОЛУЧЕННЫЙ ТОКЕН: {new_token}")
    else:
        print("\nНе удалось получить токен.")