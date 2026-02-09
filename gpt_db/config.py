from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

CONFIG_PATH = Path('.gpt_db_config.json')


@dataclass
class AppConfig:
    openai_api_key: str = ''
    openai_base_url: str = 'https://api.openai.com/v1'
    openai_model: str = 'gpt-5.2'
    databricks_host: str = ''
    databricks_token: str = ''
    databricks_warehouse_id: str = ''
    databricks_catalog: str = ''
    databricks_schema: str = ''

    @classmethod
    def load(cls, path: Path = CONFIG_PATH) -> 'AppConfig':
        if not path.exists():
            return cls()
        with path.open('r', encoding='utf-8') as fh:
            data = json.load(fh)
        return cls(**{k: data.get(k, v) for k, v in asdict(cls()).items()})

    def save(self, path: Path = CONFIG_PATH) -> None:
        with path.open('w', encoding='utf-8') as fh:
            json.dump(asdict(self), fh, indent=2)
