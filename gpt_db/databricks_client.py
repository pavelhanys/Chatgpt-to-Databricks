from __future__ import annotations

import time
from typing import Any

import requests


class DatabricksClient:
    def __init__(self, host: str, token: str, warehouse_id: str) -> None:
        self.host = host.rstrip('/')
        self.token = token
        self.warehouse_id = warehouse_id

    @property
    def _headers(self) -> dict[str, str]:
        return {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json',
        }

    def execute_sql(self, statement: str, catalog: str = '', schema: str = '') -> dict[str, Any]:
        payload: dict[str, Any] = {
            'statement': statement,
            'warehouse_id': self.warehouse_id,
            'wait_timeout': '20s',
            'disposition': 'INLINE',
        }

        if catalog:
            payload['catalog'] = catalog
        if schema:
            payload['schema'] = schema

        resp = requests.post(
            f'{self.host}/api/2.0/sql/statements',
            headers=self._headers,
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        state = data.get('status', {}).get('state')
        statement_id = data.get('statement_id')

        while state in {'PENDING', 'RUNNING'} and statement_id:
            time.sleep(1)
            poll = requests.get(
                f'{self.host}/api/2.0/sql/statements/{statement_id}',
                headers=self._headers,
                timeout=30,
            )
            poll.raise_for_status()
            data = poll.json()
            state = data.get('status', {}).get('state')

        return data
