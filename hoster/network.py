import requests
from ipaddress import IPv4Address
import json
from config import API_KEY, TIMEWEB_AZ, TIMEWEB_LOCAL_NETWORK_ID


def AssignLocalIPv4():
    """
    Получает информацию о VPC (Виртуальная LAN между VPS) и пытается вычислить следующий свободный локальный IPv4-адрес
    (на основе последнего busy_address).

    :return: Следующий свободный IPv4Address (объект ipaddress) или None при ошибке
    """
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Accept": "application/json"
    }

    url = f"https://api.timeweb.cloud/api/v2/vpcs/{TIMEWEB_LOCAL_NETWORK_ID}"   # или /v2/vpcs/{vpc_id} — проверьте по вашей версии API

    try:
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code != 200:
            print(f"Ошибка при получении VPC. Статус: {response.status_code}")
            print("Ответ:", response.text)
            response.raise_for_status()

        data = response.json()

        busy_addresses = data.get("vpc",{}).get("busy_address",'')

        if not busy_addresses:
                raise ValueError("Невозможно определить адреса в VPC")

        free_addr = str(IPv4Address(busy_addresses[-2]) + 1)

        # TODO: учитывать лимиты подсети (subnet mask) и проверять, не вышел ли адрес за пределы подсети

        return free_addr

    except requests.exceptions.RequestException as e:
        print(f"HTTP ошибка при запросе VPC {vpc_id}: {e}")
        raise
    except ValueError as e:
        print(f"Ошибка преобразования IP-адреса: {e}")
        raise
    except Exception as e:
        print(f"Неожиданная ошибка в assign_local_ipv4: {e}")
        raise

def AssignPublicIPv4():
    """
    Создаёт Floating IP (публичный IP) в Timeweb Cloud.
    :return: Строка с публичным IP-адресом (например, "185.XXX.XXX.XXX") или None при ошибке
    """
    payload = {
        "is_ddos_guard": False,
        "availability_zone": TIMEWEB_AZ
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    url = "https://api.timeweb.cloud/api/v1/floating-ips"

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=40)

        if response.status_code == 201:
            data = response.json()

            # Возможные варианты структуры ответа
            public_ip = data.get("ip",{}).get("ip",'')
            public_ip_id = data.get("ip",{}).get("id",'')

            if public_ip and public_ip_id:
                print(f"Floating IP успешно создан: {public_ip}")
                # TODO: Сохранить resource ID для последующей очистки

                return public_ip
            else:
                print("Не удалось извлечь IP из ответа:", data)
                return None

        else:
            print(f"Ошибка при создании Floating IP. Статус: {response.status_code}")
            print("Ответ сервера:", response.text)
            response.raise_for_status()
            return None

    except requests.exceptions.RequestException as e:
        print(f"HTTP ошибка при создании Floating IP: {e}")
        raise
    except Exception as e:
        print(f"Неожиданная ошибка в assign_public_ipv4: {e}")
        raise

def PublishDnsRecord():
    # TODO
    return True




