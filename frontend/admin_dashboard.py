"""
NutriAI - Standalone Admin Dashboard (Port 8502)
Completely decoupled from the patient app (frontend/app.py),
consuming FastAPI endpoints (/auth/login, /health, /admin/overview).
"""

import os
import requests
import pandas as pd
import altair as alt
import streamlit as st

API_BASE_URL = os.getenv("NUTRIAI_API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="NutriAI Admin Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

TEXT = {
    "ar": {
        "title": "🛡️ لوحة تحكم إدارة NutriAI",
        "subtitle": "متابعة المستخدمين، الجلسات، محركات الذكاء الاصطناعي، وحالة النظام",
        "login_title": "تسجيل دخول المسؤول (Admin)",
        "username": "اسم المستخدم",
        "password": "كلمة المرور",
        "login_btn": "دخول لوحة الإدارة ←",
        "not_admin": "هذا الحساب لا يملك صلاحية مسؤول (Admin).",
        "conn_err": "تعذر الاتصال بالخادم الخلفي (FastAPI على المنفذ 8000).",
        "refresh": "🔄 تحديث البيانات",
        "logout": "تسجيل الخروج",
        "health_sec": "حالة الخادم والمحركات",
        "kpi_sec": "ملخص إحصائيات النظام",
        "users_total": "إجمالي المستخدمين",
        "users_verified": "حسابات مفعّلة (OTP)",
        "sessions_total": "إجمالي الجلسات",
        "plans_total": "خطط 15 يوم مولّدة",
        "messages_total": "رسائل المحادثة",
        "charts_sec": "تحليل الاستخدام",
        "lang_chart": "توزيع اللغات (عربي / إنجليزي)",
        "plan_chart": "حالة الجلسات (بها خطة / بدون خطة)",
        "users_sec": "سجل المستخدمين المسجلين (بدون كلمات المرور)",
        "search_user": "ابحث باسم المستخدم أو البريد الإلكتروني...",
        "sessions_sec": "أحدث الجلسات والنشاط",
        "lang_toggle": "EN | English",
        "smtp_on": "مفعّل (SMTP)",
        "smtp_off": "محلي (Demo)",
        "active": "متاح ✅",
        "inactive": "غير مهيأ ⚠️",
        "no_users": "لا يوجد مستخدمون مسجلون بعد.",
        "no_sessions": "لا توجد جلسات مسجلة بعد.",
    },
    "en": {
        "title": "🛡️ NutriAI Admin Dashboard",
        "subtitle": "Standalone monitoring for users, sessions, AI providers, and system health",
        "login_title": "Administrator Login",
        "username": "Username",
        "password": "Password",
        "login_btn": "Sign In to Admin Panel →",
        "not_admin": "This account does not have Administrator privileges.",
        "conn_err": "Could not reach FastAPI backend on port 8000.",
        "refresh": "🔄 Refresh Data",
        "logout": "Logout",
        "health_sec": "System Health & Providers",
        "kpi_sec": "Platform KPIs",
        "users_total": "Total Users",
        "users_verified": "Verified Accounts (OTP)",
        "sessions_total": "Total Sessions",
        "plans_total": "15-Day Plans Generated",
        "messages_total": "Chat Messages",
        "charts_sec": "Usage Analytics",
        "lang_chart": "Language Distribution (AR / EN)",
        "plan_chart": "Session Completion (With Plan vs Pending)",
        "users_sec": "Registered Users Directory (Passwords Excluded)",
        "search_user": "Filter by username or email...",
        "sessions_sec": "Recent Sessions Activity",
        "lang_toggle": "AR | العربية",
        "smtp_on": "Live SMTP",
        "smtp_off": "Local Demo",
        "active": "Ready ✅",
        "inactive": "Not Configured ⚠️",
        "no_users": "No registered users yet.",
        "no_sessions": "No sessions recorded yet.",
    },
}


def init_admin_state():
    defaults = {
        "admin_token": None,
        "admin_user": None,
        "admin_lang": "ar",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_admin_state()


def inject_css(lang: str):
    direction = "rtl" if lang == "ar" else "ltr"
    st.markdown(
        f"""
        <style>
        html, body, [class*="css"] {{
            direction: {direction};
        }}
        .block-container {{
            padding-top: 1.2rem !important;
        }}
        .admin-card {{
            background: linear-gradient(135deg, #064e3b 0%, #022c22 100%);
            color: #ecfdf5;
            padding: 1.25rem 1.5rem;
            border-radius: 14px;
            border: 1px solid #10b981;
            margin-bottom: 1.2rem;
        }}
        .admin-card h1 {{
            margin: 0;
            font-size: 1.75rem;
        }}
        .admin-card p {{
            margin: 0.35rem 0 0 0;
            color: #a7f3d0;
            font-size: 0.95rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def api_get(path: str, token: str | None = None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        r = requests.get(f"{API_BASE_URL}{path}", headers=headers, timeout=8)
        return r.json(), r.status_code
    except Exception:
        return {"detail": "Connection error"}, 0


def api_post(path: str, payload: dict):
    try:
        r = requests.post(f"{API_BASE_URL}{path}", json=payload, timeout=8)
        return r.json(), r.status_code
    except Exception:
        return {"detail": "Connection error"}, 0


t = TEXT[st.session_state.admin_lang]
inject_css(st.session_state.admin_lang)

# Top bar
col_head, col_lang = st.columns([6, 1.2])
with col_head:
    st.markdown(
        f'<div class="admin-card"><h1>{t["title"]}</h1><p>{t["subtitle"]}</p></div>',
        unsafe_allow_html=True,
    )
with col_lang:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(t["lang_toggle"], use_container_width=True):
        st.session_state.admin_lang = "en" if st.session_state.admin_lang == "ar" else "ar"
        st.rerun()

# Login gate
if not st.session_state.admin_token:
    _, mid, _ = st.columns([1.2, 1.4, 1.2])
    with mid:
        st.subheader(t["login_title"])
        u = st.text_input(t["username"], key="adm_u")
        p = st.text_input(t["password"], type="password", key="adm_p")
        if st.button(t["login_btn"], use_container_width=True, type="primary"):
            if not u or not p:
                st.warning("يرجى إدخال اسم المستخدم وكلمة المرور / Please enter credentials.")
            else:
                data, code = api_post("/auth/login", {"username": u, "password": p})
                if code == 0:
                    st.error(t["conn_err"])
                elif code == 200:
                    if data.get("role") != "admin":
                        st.error(t["not_admin"])
                    else:
                        st.session_state.admin_token = data["access_token"]
                        st.session_state.admin_user = data["username"]
                        st.rerun()
                else:
                    st.error(data.get("detail", "Login failed"))
    st.stop()

# Action bar
c_user, c_ref, c_out = st.columns([5, 1.3, 1.2])
with c_user:
    signed_lbl = (
        f"مسجل دخول بحساب **@{st.session_state.admin_user}** (`role: admin`)"
        if st.session_state.admin_lang == "ar"
        else f"Signed in as **@{st.session_state.admin_user}** (`role: admin`)"
    )
    st.caption(signed_lbl)
with c_ref:
    if st.button(t["refresh"], use_container_width=True):
        st.rerun()
with c_out:
    if st.button(t["logout"], use_container_width=True):
        st.session_state.admin_token = None
        st.session_state.admin_user = None
        st.rerun()

# Fetch live data from FastAPI
health_data, health_code = api_get("/health")
overview_data, ov_code = api_get("/admin/overview", token=st.session_state.admin_token)

if ov_code == 401 or ov_code == 403:
    st.session_state.admin_token = None
    st.error(overview_data.get("detail", "Session expired"))
    st.rerun()

if ov_code != 200 or health_code != 200:
    st.error(t["conn_err"])
    st.stop()

# 1. System Health & Providers
st.subheader(t["health_sec"])
providers = health_data.get("providers", {})
h1, h2, h3, h4, h5 = st.columns(5)
h1.metric("FastAPI Backend", "OK ✅" if health_data.get("status") == "ok" else "Error")
h2.metric("Offline Engine", t["active"] if providers.get("offline") else t["inactive"])
h3.metric("Groq Cloud", t["active"] if providers.get("groq") else t["inactive"])
h4.metric("OpenRouter Cloud", t["active"] if providers.get("openrouter") else t["inactive"])
email_transport = health_data.get("email_transport", "local_demo")
email_label = (
    "مفعّل (OAuth2)" if email_transport == "gmail_oauth"
    else t["smtp_on"] if health_data.get("smtp_configured")
    else t["smtp_off"]
)
h5.metric("Email OTP", email_label)

st.divider()

# 2. KPI Metrics
stats = overview_data.get("stats", {})
st.subheader(t["kpi_sec"])
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(t["users_total"], stats.get("total_users", overview_data.get("total_registered_users", 0)))
k2.metric(t["users_verified"], stats.get("verified_users", 0))
k3.metric(t["sessions_total"], stats.get("total_sessions", 0))
k4.metric(t["plans_total"], stats.get("plans_generated", 0))
k5.metric(t["messages_total"], stats.get("total_messages", 0))

st.divider()

# 3. Analytics Charts
st.subheader(t["charts_sec"])
ch1, ch2 = st.columns(2)
with ch1:
    st.caption(t["lang_chart"])
    lang_map = stats.get("language_breakdown", {}) or {"ar": 0, "en": 0}
    lang_df = pd.DataFrame(
        [{"Language": k.upper(), "Sessions": v} for k, v in lang_map.items()]
    )
    lang_chart = (
        alt.Chart(lang_df)
        .mark_bar(color="#16a34a", cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=48)
        .encode(
            x=alt.X("Language:N", axis=alt.Axis(labelAngle=0, title=None)),
            y=alt.Y("Sessions:Q", axis=alt.Axis(title=None)),
            tooltip=["Language", "Sessions"],
        )
        .properties(height=260)
    )
    st.altair_chart(lang_chart, use_container_width=True)

with ch2:
    st.caption(t["plan_chart"])
    total_s = stats.get("total_sessions", 0)
    with_p = stats.get("plans_generated", 0)
    without_p = max(0, total_s - with_p)
    lbl_done = "بها خطة" if st.session_state.admin_lang == "ar" else "With Plan"
    lbl_pend = "بدون خطة" if st.session_state.admin_lang == "ar" else "Pending"
    plan_df = pd.DataFrame(
        [
            {"Status": lbl_done, "Count": with_p},
            {"Status": lbl_pend, "Count": without_p},
        ]
    )
    plan_chart = (
        alt.Chart(plan_df)
        .mark_bar(color="#0ea5e9", cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=48)
        .encode(
            x=alt.X("Status:N", sort=[lbl_done, lbl_pend], axis=alt.Axis(labelAngle=0, title=None)),
            y=alt.Y("Count:Q", axis=alt.Axis(title=None)),
            tooltip=["Status", "Count"],
        )
        .properties(height=260)
    )
    st.altair_chart(plan_chart, use_container_width=True)

st.divider()

# 4. Registered Users Table
st.subheader(t["users_sec"])
users = overview_data.get("users", [])
query = st.text_input(t["search_user"], key="adm_search")
users_df = pd.DataFrame(users)
if not users_df.empty:
    if query.strip():
        q = query.strip().lower()
        users_df = users_df[
            users_df["username"].str.lower().str.contains(q, na=False)
            | users_df["email"].str.lower().str.contains(q, na=False)
        ]
    users_df["is_verified"] = users_df["is_verified"].map(lambda x: "✅" if x else "⏳")
    st.dataframe(users_df, use_container_width=True, hide_index=True)
else:
    st.info(t["no_users"])

# 5. Recent Sessions Activity
st.subheader(t["sessions_sec"])
recent = stats.get("recent_sessions", [])
recent_df = pd.DataFrame(recent)
if not recent_df.empty:
    recent_df["has_plan"] = recent_df["has_plan"].map(lambda x: "✅" if x else "—")
    st.dataframe(recent_df, use_container_width=True, hide_index=True)
else:
    st.info(t["no_sessions"])
