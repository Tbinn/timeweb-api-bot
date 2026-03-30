import config
from datetime import datetime as datetime
import json
import requests

from .ssh import GenerateSSHKey
from .network import AssignLocalIPv4, AssignPublicIPv4, PublishDnsRecord

def GenerateServerName(instance_name):
    server_name = f'{instance_name}-{datetime.now().day}-{datetime.now().month}-{datetime.now().year}-{datetime.now().hour}-{datetime.now().minute}'
    return server_name

def CreateCloudServer(preset_id: int, instance_name: str):

    """
    Создаёт облачный сервер в Timeweb Cloud с явным заданием параметров.
    """
    server_name = GenerateServerName(instance_name)

    
    ssh_key_id = GenerateSSHKey(instance_name)
   
    local_ip = AssignLocalIPv4()
    public_ip = AssignPublicIPv4()

    server_params = {
        "is_ddos_guard": False,
        "os_id": config.TIMEWEB_OS_ID,
        "preset_id": preset_id,
        "name": server_name,
        "ssh_keys_ids": [config.ADMIN_SSH_KEY_ID, ssh_key_id],
        "network": {
            "id": config.TIMEWEB_LOCAL_NETWORK_ID,
            "local_ip": local_ip,
            "floating_ip": public_ip
        },
        "cloud_init": config.CLOUD_INIT_STRING,
        "availability_zone": config.TIMEWEB_AZ,
        "hostname": server_name.lower(),
        "project_id": config.TIMEWEB_PROJECT_ID
    }
    print(server_params)
    
    headers = {
        "Authorization": f"Bearer {config.API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    url = "https://api.timeweb.cloud/api/v1/servers"

    try:
        response = requests.post(url, json=server_params, headers=headers, timeout=60)

        if response.status_code in (201, 200):
            data = response.json()
            server = data.get("server")
            server_id = server.get("id")

            print(f"Сервер успешно создан! ID: {server_id}")

            return {
                "server_id": server_id,
                "name": server.get("name"),
                "public_ip": public_ip,
                "local_ip": public_ip,
                "full_response": server
            }

        else:
            print(f"Ошибка создания сервера. Статус: {response.status_code}")
            print("Ответ:", response.text)
            response.raise_for_status()

    except requests.exceptions.RequestException as e:
        print(f"HTTP ошибка при создании сервера: {e}")
        raise
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        raise
