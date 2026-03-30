from pydantic import BaseModel, Field
from timeweb_cloud_api.models.create_key201_response import CreateKey201Response
from timeweb_cloud_api.models.ssh_key import SshKey   # ← вот этот импорт был нужен

class PatchedCreateKey201Response(CreateKey201Response):
    """Переопределённая модель с поддержкой kebab-case 'ssh-key'"""
    
    # Переопределяем поле с alias
    ssh_key: SshKey = Field(
        default=None,
        alias="ssh_key",           
        validation_alias="ssh_key",
        serialization_alias="ssh_key"
    )

    class Config:
        """Pydantic configuration"""
        allow_population_by_field_name = True
        validate_assignment = True


# Если нужно пропатчить и другие модели (например, при получении списка ключей)
class PatchedSshKey(SshKey):
    pass  # пока не требуется, но можно добавить alias'ы если будут проблемы


# Патч в глобальный модуль (чтобы SDK использовал нашу версию)
import timeweb_cloud_api.models.create_key201_response as original_module
original_module.CreateKey201Response = PatchedCreateKey201Response