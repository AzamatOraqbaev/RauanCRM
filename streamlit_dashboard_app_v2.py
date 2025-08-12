
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

st.set_page_config(layout="wide", page_title="2GIS Sales Dashboard v2 (Prototype)")

DATA_CSV = Path("/mnt/data/sample_deals_v2.csv")

# -------------------- Simple Auth (prototype) --------------------
# In production replace with proper OAuth / SSO
USERS = {
    "admin": {"password":"adminpass","role":"admin","name":"Администратор"},
    "aleksey": {"password":"aleksey123","role":"manager","name":"Алексей"},
    "viktor": {"password":"viktor123","role":"manager","name":"Виктор"},
    "olga": {"password":"olga123","role":"manager","name":"Ольга"},
    "irina": {"password":"irina123","role":"manager","name":"Ирина"},
    "m5": {"password":"m5123","role":"manager","name":"Менеджер5"},
    "m6": {"password":"m6123","role":"manager","name":"Менеджер6"},
}

def load_data():
    if DATA_CSV.exists():
        return pd.read_csv(DATA_CSV, dtype={"prev_gruz":float,"prev_money":float})
    else:
        return pd.DataFrame(columns=["id","company","type","gruz","money","paid","prev_gruz","prev_money","instalments","manager","signed"])

def save_data(df):
    df.to_csv(DATA_CSV, index=False)

# -------------------- Auth UI --------------------
if "user" not in st.session_state:
    st.session_state.user = None

with st.sidebar:
    st.title("Вход / Профиль")
    if st.session_state.user is None:
        username = st.text_input("Логин")
        password = st.text_input("Пароль", type="password")
        if st.button("Войти"):
            u = USERS.get(username)
            if u and u["password"] == password:
                st.session_state.user = {"username":username, "role":u["role"], "name":u["name"]}
                st.success(f"Вошли как {u['name']} ({u['role']})")
            else:
                st.error("Неверный логин/пароль (prototype).")
    else:
        st.write(f"Пользователь: **{st.session_state.user['name']}**")
        st.write(f"Роль: **{st.session_state.user['role']}**")
        if st.button("Выйти"):
            st.session_state.user = None
            st.experimental_rerun()

st.title("2GIS — Геймифицированный дашборд продаж (v2 prototype)")

# Load data
df = load_data()

# Basic settings
st.sidebar.markdown("---")
st.sidebar.header("Настройки плана")
total_plan = st.sidebar.number_input("Общий план (₸)", value=20000000, step=100000)
plan_gruz = st.sidebar.number_input("План по грузу (₸)", value=2666666, step=10000)
plan_money = st.sidebar.number_input("План по деньгам (₸)", value=16000000, step=100000)
instalment_total = st.sidebar.number_input("План рассрочки (₸)", value=4000000, step=10000)

# List of managers inferred from data or default
managers = sorted(list(df['manager'].dropna().unique())) if not df.empty else ["Алексей","Виктор","Ольга","Ирина","Менеджер5","Менеджер6"]
st.sidebar.markdown("**Менеджеры (редактируемые)**")
managers_input = []
for i in range(max(6, len(managers))):
    default = managers[i] if i < len(managers) else f"Менеджер{i+1}"
    managers_input.append(st.sidebar.text_input(f"Менеджер {i+1}", value=default, key=f"mgr_{i}"))

# -------------------- Main UI --------------------
# Add / Edit forms (role-based)
st.markdown("## Сделки и операции")

if st.session_state.user is None:
    st.info("Чтобы редактировать сделки, войдите в систему в сайдбаре. (Prototype: локальная auth)")
else:
    role = st.session_state.user['role']
    name = st.session_state.user['name']

    # Add new deal form (admins can assign to any manager; managers default to themselves)
    st.subheader("Добавить новую сделку")
    with st.form("add_deal"):
        company = st.text_input("Компания", value="")
        typ = st.selectbox("Тип сделки", ["new","renewal"])
        gruz = st.number_input("Груз (₸)", value=100000, step=1000)
        money = st.number_input("Деньги (₸)", value=500000, step=1000)
        paid = st.number_input("Оплачено (₸)", value=0, step=1000)
        inst = st.selectbox("Число траншей (1-4)", [1,2,3,4], index=0)
        signed = st.date_input("Дата подписания", value=pd.to_datetime("today"))
        if role=="admin":
            mgr = st.selectbox("Менеджер", managers_input)
        else:
            mgr = name
            st.write("Менеджер: ", mgr)
        submitted = st.form_submit_button("Добавить сделку")
        if submitted:
            new_id = int(df['id'].max()+1) if not df.empty else 1
            prev_g = None
            prev_m = None
            df = df.append({"id":new_id,"company":company,"type":typ,"gruz":gruz,"money":money,"paid":paid,"prev_gruz":prev_g,"prev_money":prev_m,"instalments":inst,"manager":mgr,"signed":signed.strftime('%Y-%m-%d')}, ignore_index=True)
            save_data(df)
            st.success("Сделка добавлена.")
            st.experimental_rerun()

    # Edit deals - show only manager's deals for managers, all for admin
    st.subheader("Редактировать сделки")
    editable_df = df if role=="admin" else df[df['manager']==name]
    if editable_df.empty:
        st.info("Нет доступных сделок для редактирования.")
    else:
        # Select company to edit
        sel = st.selectbox("Выберите сделку для редактирования (по id и компании)", [(int(r.id), f\"{int(r.id)} - {r.company}\") for r in editable_df.itertuples()])
        sel_id = sel[0] if isinstance(sel, tuple) else int(sel[0])
        row = df[df['id']==sel_id].iloc[0].to_dict()

        with st.form("edit_form"):
            st.write(f\"Редактирование сделки ID {int(row['id'])}\")
            company = st.text_input("Компания", value=row['company'])
            typ = st.selectbox("Тип сделки", ["new","renewal"], index=0 if row['type']=="new" else 1)
            gruz = st.number_input("Груз (₸)", value=int(row['gruz']), step=1000)
            money = st.number_input("Деньги (₸)", value=int(row['money']), step=1000)
            paid = st.number_input("Оплачено (₸)", value=int(row['paid']), step=1000)
            inst = st.selectbox("Число траншей (1-4)", [1,2,3,4], index=int(row.get('instalments',1))-1)
            signed = st.date_input("Дата подписания", value=pd.to_datetime(row['signed']))
            if role=="admin":
                mgr = st.selectbox("Менеджер", managers_input, index=managers_input.index(row['manager']) if row['manager'] in managers_input else 0)
            else:
                mgr = name
                st.write("Менеджер: ", mgr)
            save = st.form_submit_button("Сохранить изменения")
            delete = st.form_submit_button("Удалить сделку")
            if save:
                df.loc[df['id']==sel_id, ['company','type','gruz','money','paid','instalments','manager','signed']] = [company, typ, gruz, money, paid, inst, mgr, signed.strftime('%Y-%m-%d')]
                save_data(df)
                st.success("Сделка обновлена.")
                st.experimental_rerun()
            if delete:
                df = df[df['id']!=sel_id]
                save_data(df)
                st.success("Сделка удалена.")
                st.experimental_rerun()

# -------------------- KPI and Gamification Display --------------------
# Common calculations
W_new = 1.0
W_renewal = 0.7
B_bonus = 1.3

def contribution_row(row, gruz_plan, money_plan):
    cont_gruz = (row['gruz'] / gruz_plan) if gruz_plan>0 else 0
    cont_money = (row['paid'] / money_plan) if money_plan>0 else 0
    base = (cont_gruz + cont_money) / 2.0
    weight = W_new if row['type']=='new' else W_renewal
    bonus = 1.0
    if row['type']=='renewal':
        prev_g = row['prev_gruz'] if not pd.isna(row['prev_gruz']) else 0
        prev_m = row['prev_money'] if not pd.isna(row['prev_money']) else 0
        if (row['gruz'] >= prev_g) and (row['money'] >= prev_m):
            bonus = B_bonus
    return base * weight * bonus

# compute per-manager summary
summary_rows = []
for mgr in sorted(df['manager'].unique()):
    mgr_df = df[df['manager']==mgr]
    gruz_actual = mgr_df['gruz'].sum()
    money_paid = mgr_df['paid'].sum()
    contribs = mgr_df.apply(lambda r: contribution_row(r, plan_gruz, plan_money), axis=1) if not mgr_df.empty else pd.Series(dtype=float)
    total_pct = contribs.sum()*100
    # badges simple logic
    badges = []
    if total_pct >= 100:
        badges.append("🏆 План выполнен")
    if ((mgr_df['type']=="renewal") & ( (mgr_df['gruz']>=mgr_df['prev_gruz']) & (mgr_df['money']>=mgr_df['prev_money']) )).any():
        badges.append("🔒 Удержание клиентов")
    summary_rows.append({"manager":mgr,"companies":len(mgr_df),"gruz_actual":int(gruz_actual),"money_paid":int(money_paid),"pct":round(total_pct,2),"badges":", ".join(badges)})

summary_df = pd.DataFrame(summary_rows).sort_values(by="pct", ascending=False)

st.markdown("---")
st.header("Сводка по менеджерам")
col1, col2 = st.columns([2,1])
with col1:
    st.dataframe(summary_df[['manager','companies','gruz_actual','money_paid','pct','badges']], use_container_width=True)
with col2:
    # Simple gamified visuals
    st.metric("Общий прогресс (груз/деньги среднее)", f\"{round(((df['gruz'].sum()/plan_gruz)+(df['paid'].sum()/plan_money))/2*100,2)}%\") 
    # show top badge
    if not summary_df.empty and summary_df.iloc[0]['pct']>0:
        st.success(f\"Лидер: {summary_df.iloc[0]['manager']} — {summary_df.iloc[0]['pct']}%\") 
        st.balloons()

# Leaderboard bars
st.markdown("---")
st.subheader("Лидерборд (вклад в план, %)")
for i, r in summary_df.iterrows():
    st.progress(min(100, r['pct']/1.0/1.0))  # simple progress bar visualization
    st.write(f\"**{r['manager']}** — {r['pct']}% ({r['companies']} компаний) — {r['badges']}\")

# Show deals table with inline highlights
st.markdown("---")
st.subheader(\"Сделки (цветовая подсветка рассрочки/удержания)\")
def highlight_row(row):
    if row['instalments']>1 and row['paid']<row['money']:
        return ['background-color: #fff4e5']*len(row)
    if row['type']=='renewal' and (not pd.isna(row['prev_gruz']) and row['gruz']>=row['prev_gruz'] and not pd.isna(row['prev_money']) and row['money']>=row['prev_money']):
        return ['background-color: #e8fff0']*len(row)
    return ['']*len(row)

st.dataframe(df.style.apply(highlight_row, axis=1), use_container_width=True)

# Footer: Notes about deployment and Google Sheets
st.markdown(\"---\")
st.info(\"Прототип: данные сохраняются в CSV на сервере. Для совместной работы и постоянного хранения подключите Google Sheets или базу данных. В продакшене используйте SSO (Keycloak/Okta) или Google OAuth).\")
st.write(\"**Далее:** я могу помочь задеплоить этот прототип на Streamlit Cloud и связать с Google Sheets для онлайн-редактирования со смартфона. Напиши — и я подробно опишу шаги, или подготовлю GitHub-репозиторий с этим кодом.\")
