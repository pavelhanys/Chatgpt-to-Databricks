from __future__ import annotations

from openai import OpenAI


SYSTEM_PROMPT = (
    'You are a senior analytics engineer. Convert user requests into a single safe Databricks SQL '
    'query. Return only SQL with no markdown.'
)


class GPTClient:
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def generate_sql(self, user_prompt: str, catalog: str = '', schema: str = '') -> str:
        namespace_hint = ''
        if catalog and schema:
            namespace_hint = f'Use tables from `{catalog}`.`{schema}` when possible.'

        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {'role': 'system', 'content': f'{SYSTEM_PROMPT} {namespace_hint}'.strip()},
                {'role': 'user', 'content': user_prompt},
            ],
            temperature=0.1,
        )
        return completion.choices[0].message.content.strip()
