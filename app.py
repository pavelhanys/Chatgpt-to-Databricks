from __future__ import annotations

import streamlit as st

from gpt_db.config import AppConfig
from gpt_db.databricks_client import DatabricksClient
from gpt_db.openai_client import GPTClient

st.set_page_config(page_title='GPT_DB', page_icon='🧠', layout='wide')
st.title('🧠 GPT_DB')
st.caption('Generate Databricks SQL with ChatGPT and run it directly from one interface.')


if 'config' not in st.session_state:
    st.session_state.config = AppConfig.load()

config: AppConfig = st.session_state.config

settings_tab, query_tab = st.tabs(['Settings', 'Query'])

with settings_tab:
    st.subheader('Connection Settings')
    st.write('Enter credentials for OpenAI (ChatGPT) and Databricks.')

    col1, col2 = st.columns(2)
    with col1:
        config.openai_api_key = st.text_input('OpenAI API Key', value=config.openai_api_key, type='password')
        config.openai_base_url = st.text_input('OpenAI Base URL', value=config.openai_base_url)
        config.openai_model = st.text_input('OpenAI Model', value=config.openai_model)

    with col2:
        config.databricks_host = st.text_input(
            'Databricks Workspace URL',
            value=config.databricks_host,
            placeholder='https://adb-xxxx.azuredatabricks.net',
        )
        config.databricks_token = st.text_input('Databricks API Token', value=config.databricks_token, type='password')
        config.databricks_warehouse_id = st.text_input('Databricks SQL Warehouse ID', value=config.databricks_warehouse_id)
        config.databricks_catalog = st.text_input('Databricks Catalog (optional)', value=config.databricks_catalog)
        config.databricks_schema = st.text_input('Databricks Schema (optional)', value=config.databricks_schema)

    if st.button('Save settings locally'):
        config.save()
        st.success('Settings saved to .gpt_db_config.json')

with query_tab:
    st.subheader('Prompt & Results')
    prompt = st.text_area('Describe what data you need', height=180, placeholder='Example: Show daily sales for last 30 days.')

    if st.button('Run with GPT-5.2 + Databricks', type='primary'):
        missing_fields = [
            ('OpenAI API Key', config.openai_api_key),
            ('Databricks Workspace URL', config.databricks_host),
            ('Databricks API Token', config.databricks_token),
            ('Databricks SQL Warehouse ID', config.databricks_warehouse_id),
        ]
        missing = [name for name, value in missing_fields if not value]

        if not prompt.strip():
            st.error('Please enter a prompt before running.')
        elif missing:
            st.error(f"Missing required settings: {', '.join(missing)}")
        else:
            with st.spinner('Generating SQL from prompt...'):
                gpt = GPTClient(
                    api_key=config.openai_api_key,
                    base_url=config.openai_base_url,
                    model=config.openai_model,
                )
                sql = gpt.generate_sql(prompt, config.databricks_catalog, config.databricks_schema)

            st.markdown('#### Generated SQL')
            st.code(sql, language='sql')

            with st.spinner('Running query in Databricks...'):
                dbx = DatabricksClient(
                    host=config.databricks_host,
                    token=config.databricks_token,
                    warehouse_id=config.databricks_warehouse_id,
                )
                result = dbx.execute_sql(sql, config.databricks_catalog, config.databricks_schema)

            status = result.get('status', {}).get('state', 'UNKNOWN')
            st.markdown(f'#### Databricks status: `{status}`')

            if status == 'SUCCEEDED':
                data_array = result.get('result', {}).get('data_array', [])
                manifest = result.get('manifest', {}).get('schema', {}).get('columns', [])
                if data_array and manifest:
                    headers = [c.get('name', 'column') for c in manifest]
                    rows = [dict(zip(headers, row)) for row in data_array]
                    st.dataframe(rows, use_container_width=True)
                else:
                    st.info('Query succeeded but no rows were returned.')
            else:
                st.error('Query did not succeed. Raw response shown below:')
                st.json(result)
