
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Sales Dashboard Mobile", page_icon="📊", layout="wide")

st.markdown(
    "<h2 style='text-align: center; color: #4CAF50;'>📊 Мобильный Дашборд Продаж</h2>",
    unsafe_allow_html=True
)

# Загрузка данных
@st.cache_data
def load_data():
    try:
        return pd.read_csv("sample_deals_v2.csv")
    except:
        return pd.DataFrame(columns=["Менеджер", "Компания", "Сумма", "Тип", "Статус"])

df = load_data()

# Прогресс по плану
plan_money = 16000000
plan_gruz = 2666666

col1, col2 = st.columns(2)
with col1:
    st.metric("💰 План по деньгам", f"{plan_money:,} тг".replace(",", " "))
with col2:
    st.metric("📦 План по грузу", f"{plan_gruz:,} тг".replace(",", " "))

progress_money = min(df[df['Тип']=="Деньги"]["Сумма"].sum() / plan_money, 1.0)
progress_gruz = min(df[df['Тип']=="Груз"]["Сумма"].sum() / plan_gruz, 1.0)

st.progress(progress_money)
st.progress(progress_gruz)

# Добавление сделки
with st.expander("➕ Добавить/редактировать сделку"):
    with st.form("deal_form", clear_on_submit=True):
        manager = st.text_input("Имя менеджера")
        company = st.text_input("Компания")
        amount = st.number_input("Сумма (тг)", min_value=0, step=1000)
        deal_type = st.selectbox("Тип", ["Деньги", "Груз"])
        status = st.selectbox("Статус", ["В процессе", "Закрыта"])
        submitted = st.form_submit_button("Сохранить")
        if submitted:
            new_row = {"Менеджер": manager, "Компания": company, "Сумма": amount, "Тип": deal_type, "Статус": status}
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            df.to_csv("sample_deals_v2.csv", index=False)
            st.success("✅ Сделка сохранена!")

# Таблица сделок
st.markdown("### 📋 Список сделок")
st.dataframe(df, use_container_width=True)
