
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Sales Dashboard", layout="wide")

# --- Планы ---
plan_money = 16000000
plan_gruz = 2666666
plan_rassrochka = 4000000

# --- Инициализация данных в сессии ---
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=["Менеджер", "Тип", "Сумма", "Комментарий"])

df = st.session_state.df

# --- Заголовок ---
st.title("📊 Sales Dashboard")
st.subheader("Отслеживание выполнения плана с геймификацией")

# --- Форма добавления сделки ---
with st.form("add_deal"):
    col1, col2 = st.columns(2)
    with col1:
        manager = st.text_input("Имя менеджера")
        deal_type = st.selectbox("Тип", ["Деньги", "Груз", "Рассрочка"])
    with col2:
        amount = st.number_input("Сумма", min_value=0, step=1000)
        comment = st.text_input("Комментарий")
    submitted = st.form_submit_button("Добавить сделку")

    if submitted:
        new_row = pd.DataFrame([[manager, deal_type, amount, comment]],
                               columns=["Менеджер", "Тип", "Сумма", "Комментарий"])
        st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True)
        st.success("Сделка добавлена!")

df = st.session_state.df

# --- Прогресс ---
total_money = df[df["Тип"] == "Деньги"]["Сумма"].sum() if "Тип" in df.columns else 0
total_gruz = df[df["Тип"] == "Груз"]["Сумма"].sum() if "Тип" in df.columns else 0
total_rassrochka = df[df["Тип"] == "Рассрочка"]["Сумма"].sum() if "Тип" in df.columns else 0

st.write("### 📈 Прогресс по плану")
st.metric("Деньги", f"{total_money:,} / {plan_money:,}")
st.progress(min(total_money / plan_money, 1.0))

st.metric("Груз", f"{total_gruz:,} / {plan_gruz:,}")
st.progress(min(total_gruz / plan_gruz, 1.0))

st.metric("Рассрочка", f"{total_rassrochka:,} / {plan_rassrochka:,}")
st.progress(min(total_rassrochka / plan_rassrochka, 1.0))

# --- Таблица всех сделок ---
st.write("### 📋 Все сделки")
st.dataframe(df)
