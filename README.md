
# Sales Dashboard Gamified (Streamlit)

Этот проект — интерактивный дашборд для отдела продаж с геймификацией, редактированием сделок, авторизацией и настройкой планов.

## Как развернуть на Streamlit Cloud

1. Создайте аккаунт на [Streamlit Cloud](https://streamlit.io/cloud) и на [GitHub](https://github.com).
2. Разархивируйте этот архив и загрузите файлы (`streamlit_dashboard_app_v2.py`, `sample_deals_v2.csv`, `requirements.txt`) в новый GitHub репозиторий.
3. В Streamlit Cloud нажмите "New app" → выберите ваш репозиторий → в поле "Main file path" укажите `streamlit_dashboard_app_v2.py`.
4. Нажмите Deploy.
5. Через ~1 минуту получите ссылку на дашборд, работающий на телефоне и компьютере.

## Локальный запуск (для теста)
```bash
pip install -r requirements.txt
streamlit run streamlit_dashboard_app_v2.py
```
    