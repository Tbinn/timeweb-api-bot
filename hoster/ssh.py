import paramiko
import json
import requests
from config import API_KEY

def GenerateSSHKey(name: str):
    """
    Генерирует SSH-ключ (RSA 4096) и загружает публичную часть в Timeweb Cloud.
    :param name: Базовое имя для ключа (будет добавлен префикс 'ssh-')
    :return: ID созданного SSH-ключа или None в случае ошибки
    """
    # 1. Генерация ключевой пары
    private_key = paramiko.RSAKey.generate(4096)   # TODO: securely store private key!
    
    # Получаем публичный ключ в формате OpenSSH
    public_key_str = f"{private_key.get_name()} {private_key.get_base64()} paramiko-generated"

    # 2. Подготовка данных для API
    payload = {
        "name": f"ssh-{name}",
        "body": public_key_str,
        "is_default": False
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    url = "https://api.timeweb.cloud/api/v1/ssh-keys"

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        # Обработка ошибок
        if response.status_code == 201:  # Успешное создание
            key_id = response.json().get("ssh_key",{}).get("id","")
            print("SSH ключ успешно создан:", key_id)
            # TODO: сохранить приватный ключ и key_id
            return key_id
        else:
            print(f"Ошибка при создании SSH-ключа. Статус: {response.status_code}")
            print("Ответ:", response.text)
            response.raise_for_status()
            return None

    except requests.exceptions.RequestException as e:
        print(f"HTTP ошибка при вызове /ssh-keys: {e}")
        raise
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        raise