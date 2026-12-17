"""
NutriAI - Streamlit Frontend
Bilingual (Arabic / English) with Dark / Light Mode, Clean UI, and Real PDF Export
"""

import re
import html
import markdown as md_lib
import streamlit as st
import streamlit.components.v1 as components
import requests
import json
from datetime import datetime

# ══════════════════════════════════════════════════════════════════════════════
# CONFIG & PAGE SETUP
# ══════════════════════════════════════════════════════════════════════════════

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="NutriAI - Personalized Nutrition",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# DICTIONARY FOR BILINGUAL LOCALIZATION
# ══════════════════════════════════════════════════════════════════════════════

T = {
    "ar": {
        "tagline": "نظام التغذية العلاجية الذكي المخصص",
        "login": "تسجيل الدخول",
        "register": "إنشاء حساب جديد",
        "username": "اسم المستخدم",
        "password": "كلمة المرور",
        "email": "البريد الإلكتروني",
        "login_btn": "تسجيل الدخول ←",
        "create_account": "إنشاء الحساب ←",
        "login_success": "تم تسجيل الدخول بنجاح!",
        "account_created": "تم إنشاء الحساب بنجاح! يرجى تسجيل الدخول.",
        "otp_title": "تفعيل البريد الإلكتروني (OTP)",
        "otp_prompt": "أدخل رمز التحقق المكون من 6 أرقام المرسل إلى بريدك الإلكتروني:",
        "otp_code": "رمز التحقق (6 أرقام)",
        "verify_otp_btn": "تفعيل الحساب والدخول ←",
        "resend_otp_btn": "إعادة إرسال الرمز",
        "back_to_reg_btn": "رجوع",
        "otp_sent_smtp": "تم إرسال رمز التفعيل إلى بريدك الإلكتروني:",
        "otp_sent_demo": "لم يُرسل بريد؛ رمز التفعيل المحلي للتجربة:",
        "otp_verified_ok": "تم تفعيل الحساب وتسجيل الدخول بنجاح!",
        "fill_all": "يرجى ملء جميع الحقول المطلوبة.",
        "theme": "المظهر / Theme",
        "dark": "🌙 الوضع الليلي (Dark)",
        "light": "☀️ الوضع المضيء (Light)",
        "language": "اللغة / Language",
        "lang_ar": "🇪🇬 العربية",
        "lang_en": "🇺🇸 English",
        "ai_provider": "محرك الذكاء الاصطناعي",
        "new_plan": "+ خطة غذائية جديدة",
        "previous_plans": "الخطط السابقة المحفوظة",
        "logout": "تسجيل الخروج",
        "profile_title": "ملفك الصحي والبدني",
        "profile_desc": "أدخل بياناتك بدقة لتوليد نظام غذائي مخصص وآمن طبياً لمدة 15 يوماً.",
        "age": "العمر (سنة)",
        "height": "الطول (سم)",
        "weight": "الوزن (كجم)",
        "gender": "الجنس",
        "male": "ذكر",
        "female": "أنثى",
        "activity": "مستوى النشاط البدني",
        "act_sedentary": "🪑 قليل الحركة (عمل مكتبي)",
        "act_light": "🚶 نشاط خفيف (1-3 أيام/أسبوع)",
        "act_moderate": "🏃 نشاط متوسط (3-5 أيام/أسبوع)",
        "act_active": "💪 نشيط (6-7 أيام/أسبوع)",
        "act_very_active": "🔥 نشيط جداً (رياضي محترف)",
        "goal": "الهدف الصحي",
        "goal_lose": "⬇️ خسارة الوزن والدهون",
        "goal_maintain": "⚖️ تثبيت الوزن والمحافظة",
        "goal_muscle": "⬆️ زيادة الكتلة العضلية",
        "medical_header": "الحالات والأمراض الطبية",
        "diabetes": "🩸 مرض السكري",
        "hypertension": "❤️ ارتفاع ضغط الدم",
        "cholesterol": "🫀 ارتفاع الكوليسترول",
        "thyroid": "🦋 اضطراب الغدة الدرقية",
        "other_medical": "حالات أو أمراض أخرى",
        "allergies_header": "الحساسيات وعدم تحمل الأطعمة",
        "food_allergies": "الحساسيات الغذائية المعروفة",
        "other_allergies": "حساسيات طعام أخرى",
        "lactose": "🥛 عدم تحمل اللاكتوز (مشتقات الحليب)",
        "gluten": "🌾 عدم تحمل الجلوتين (القمح)",
        "other_intolerances": "أنواع عدم تحمل أخرى",
        "diet_meds_header": "النمط الغذائي والأدوية",
        "diet_pref": "النمط الغذائي المفضل",
        "diet_regular": "🍽️ متوازن وعادي",
        "diet_veg": "🥦 نباتي (Vegetarian)",
        "diet_vegan": "🌱 نباتي صرف (Vegan)",
        "diet_keto": "🥑 كيتو (Keto)",
        "medications": "الأدوية والمكملات الحالية",
        "special_notes": "ملاحظات وتفضيلات إضافية",
        "generate_btn": "🌿 إنشاء خطتي الغذائية لـ 15 يوماً",
        "analyzing": "🧠 جاري تحليل ملفك الصحي وتوليد الخطة المخصصة طبياً...",
        "plan_title": "خطتك الغذائية المخصصة لـ 15 يوماً",
        "cals_day": "سعرة / اليوم",
        "protein": "البروتين",
        "carbs": "الكربوهيدرات",
        "fat": "الدهون",
        "medical_notes": "التعديلات والاحتياطات الطبية المعتمدة",
        "breakfast": "الإفطار",
        "lunch": "الغداء",
        "dinner": "العشاء",
        "snack": "سناك",
        "chat_title": "المحادثة مع المساعد التغذوي الذكي",
        "chat_desc": "اسأل المساعد الذكي عن أي استفسار أو بدائل غذائية أو نصائح للطهي.",
        "chat_placeholder": "اكتب رسالتك أو استفسارك هنا...",
        "send": "إرسال ←",
        "clear": "مسح المحادثة",
        "you": "أنت",
        "assistant": "🥗 NutriAI المساعد الذكي",
        "no_plan": "لا توجد خطة محملة لهذه الجلسة.",
        "back_to_form": "← إنشاء خطة جديدة",
        "download_pdf": "📄 تحميل الخطة كملف PDF رسمي (15 يوماً)",
        "choose_options": "اختر من القائمة...",
    },
    "en": {
        "tagline": "Personalized Clinical Nutrition",
        "login": "Login",
        "register": "Register",
        "username": "Username",
        "password": "Password",
        "email": "Email",
        "login_btn": "Login →",
        "create_account": "Create Account →",
        "login_success": "Logged in successfully!",
        "account_created": "Account created! Please login.",
        "otp_title": "Email Verification (OTP)",
        "otp_prompt": "Enter the 6-digit verification code sent to your email:",
        "otp_code": "Verification Code (6 digits)",
        "verify_otp_btn": "Verify & Login →",
        "resend_otp_btn": "Resend Code",
        "back_to_reg_btn": "Back",
        "otp_sent_smtp": "Verification code sent to your email:",
        "otp_sent_demo": "No email was sent; local demo verification code:",
        "otp_verified_ok": "Account verified and logged in!",
        "fill_all": "Please fill all fields.",
        "theme": "Theme / المظهر",
        "dark": "🌙 Dark Mode",
        "light": "☀️ Light Mode",
        "language": "Language / اللغة",
        "lang_ar": "🇪🇬 Arabic",
        "lang_en": "🇺🇸 English",
        "ai_provider": "AI Provider",
        "new_plan": "+ New Diet Plan",
        "previous_plans": "Saved Previous Plans",
        "logout": "Logout",
        "profile_title": "Your Health Profile",
        "profile_desc": "Fill in your details to generate a medically safe, personalized 15-day meal plan.",
        "age": "Age",
        "height": "Height (cm)",
        "weight": "Weight (kg)",
        "gender": "Gender",
        "male": "Male",
        "female": "Female",
        "activity": "Activity Level",
        "act_sedentary": "🪑 Sedentary (desk job)",
        "act_light": "🚶 Light (1-3 days/week)",
        "act_moderate": "🏃 Moderate (3-5 days/week)",
        "act_active": "💪 Active (6-7 days/week)",
        "act_very_active": "🔥 Very Active (athlete)",
        "goal": "Goal",
        "goal_lose": "⬇️ Lose Weight",
        "goal_maintain": "⚖️ Maintain Weight",
        "goal_muscle": "⬆️ Gain Muscle",
        "medical_header": "Medical Conditions",
        "diabetes": "🩸 Diabetes",
        "hypertension": "❤️ Hypertension",
        "cholesterol": "🫀 High Cholesterol",
        "thyroid": "🦋 Thyroid Disorder",
        "other_medical": "Other medical conditions",
        "allergies_header": "Allergies & Intolerances",
        "food_allergies": "Food Allergies",
        "other_allergies": "Other food allergies",
        "lactose": "🥛 Lactose Intolerance",
        "gluten": "🌾 Gluten Intolerance",
        "other_intolerances": "Other intolerances",
        "diet_meds_header": "Diet & Medications",
        "diet_pref": "Diet Preference",
        "diet_regular": "🍽️ Regular",
        "diet_veg": "🥦 Vegetarian",
        "diet_vegan": "🌱 Vegan",
        "diet_keto": "🥑 Keto",
        "medications": "Current Medications",
        "special_notes": "Special Notes",
        "generate_btn": "🌿 Generate My 15-Day Meal Plan",
        "analyzing": "🧠 Analyzing your health profile and generating your clinical plan...",
        "plan_title": "Your Personalized 15-Day Plan",
        "cals_day": "Calories / Day",
        "protein": "Protein",
        "carbs": "Carbs",
        "fat": "Fat",
        "medical_notes": "Clinical Adjustments & Precautions",
        "breakfast": "Breakfast",
        "lunch": "Lunch",
        "dinner": "Dinner",
        "snack": "Snack",
        "chat_title": "Chat with NutriAI Assistant",
        "chat_desc": "Ask anything about your meal plan, substitutions, or cooking tips.",
        "chat_placeholder": "Type your message or question here...",
        "send": "Send →",
        "clear": "Clear",
        "you": "You",
        "assistant": "🥗 NutriAI Assistant",
        "no_plan": "No meal plan loaded for this session.",
        "back_to_form": "← Create New Plan",
        "download_pdf": "📄 Download Official Meal Plan (PDF)",
        "choose_options": "Choose options...",
    }
}

# ══════════════════════════════════════════════════════════════════════════════
# DYNAMIC CSS (Dark / Light Theme + RTL / LTR Support)
# ══════════════════════════════════════════════════════════════════════════════

def inject_styles(theme: str, lang: str):
    is_ar = (lang == "ar")
    is_dark = (theme == "dark")

    direction   = "rtl" if is_ar else "ltr"
    text_align  = "right" if is_ar else "left"
    margin_side = "margin-right" if is_ar else "margin-left"

    if is_dark:
        bg_main       = "#0f1117"
        bg_sidebar    = "#13191a"
        bg_card       = "#13191a"
        bg_day        = "#111a11"
        bg_input      = "#1b2426"
        input_border  = "#2f5a38"
        text_color    = "#f1f5f9"
        label_color   = "#e2e8f0"
        text_muted    = "#94a3b8"
        border_color  = "#243b2a"
        accent_color  = "#a8d5a2"
        badge_cal     = "#86efac"
        chat_user_bg  = "#1a2e1a"
        chat_user_brd = "#2a4a2a"
        chat_user_txt = "#e2f5e2"
        chat_bot_bg   = "#131a13"
        chat_bot_brd  = "#243b2a"
        chat_bot_txt  = "#e2ece2"
        disc_bg       = "#1a1510"
        disc_brd      = "#3a2a10"
        disc_txt      = "#c8b27c"
    else:
        bg_main       = "#f8faf8"
        bg_sidebar    = "#ffffff"
        bg_card       = "#ffffff"
        bg_day        = "#ffffff"
        bg_input      = "#ffffff"
        input_border  = "#cbd5e1"
        text_color    = "#111827"
        label_color   = "#111827"
        text_muted    = "#374151"
        border_color  = "#cbd5e1"
        accent_color  = "#15803d"
        badge_cal     = "#16a34a"
        chat_user_bg  = "#e8f5e9"
        chat_user_brd = "#c8e6c9"
        chat_user_txt = "#1b5e20"
        chat_bot_bg   = "#f1f5f9"
        chat_bot_brd  = "#cbd5e1"
        chat_bot_txt  = "#1e293b"
        disc_bg       = "#fffbeb"
        disc_brd      = "#fde68a"
        disc_txt      = "#92400e"

    # Segmented Switcher & Lucide Icon Variables (NutriAI Premium SaaS Palette)
    container_bg     = "#171A20" if is_dark else "#F8FAFC"
    container_border = "#303A32" if is_dark else "#E2E8F0"
    text_inactive    = "#94A3B8" if is_dark else "#64748B"
    text_hover       = "#F3F4F6" if is_dark else "#0F172A"
    hover_bg         = "rgba(255, 255, 255, 0.06)" if is_dark else "rgba(0, 0, 0, 0.05)"
    icon_stroke      = "%2322c55e" if is_dark else "%2316a34a"

    languages_svg = (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' "
        f"fill='none' stroke='{icon_stroke}' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E"
        "%3Cpath d='m5 8 6 6'/%3E%3Cpath d='m4 14 6-6 2-3'/%3E%3Cpath d='M2 5h12'/%3E%3Cpath d='M7 2h1'/%3E"
        "%3Cpath d='m22 22-5-10-5 10'/%3E%3Cpath d='M14 18h6'/%3E%3C/svg%3E"
    )
    moon_svg = (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' "
        f"fill='none' stroke='{icon_stroke}' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E"
        "%3Cpath d='M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z'/%3E%3C/svg%3E"
    )
    sun_svg = (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' "
        f"fill='none' stroke='{icon_stroke}' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E"
        "%3Ccircle cx='12' cy='12' r='4'/%3E"
        "%3Cpath d='M12 2v2'/%3E%3Cpath d='M12 20v2'/%3E"
        "%3Cpath d='m4.93 4.93 1.41 1.41'/%3E%3Cpath d='m17.66 17.66 1.41 1.41'/%3E"
        "%3Cpath d='M2 12h2'/%3E%3Cpath d='M20 12h2'/%3E"
        "%3Cpath d='m6.34 17.66-1.41 1.41'/%3E%3Cpath d='m19.07 4.93-1.41 1.41'/%3E%3C/svg%3E"
    )

    day_border = f"border-right: 4px solid #16a34a; border-radius: 8px 0 0 8px;" if is_ar else f"border-left: 4px solid #16a34a; border-radius: 0 8px 8px 0;"

    # ── Precomputed NutriAI Toggle Switch Active/Muted States ──
    active_green = "#4ade80" if is_dark else "#16a34a"
    muted_text = "#64748b" if is_dark else "#94a3b8"

    lang_ar_color = active_green if is_ar else muted_text
    lang_ar_opacity = "1" if is_ar else "0.7"
    lang_ar_weight = "700" if is_ar else "500"

    lang_en_color = active_green if not is_ar else muted_text
    lang_en_opacity = "1" if not is_ar else "0.7"
    lang_en_weight = "700" if not is_ar else "500"

    sun_opacity = "1" if not is_dark else "0.7"
    sun_transform = "scale(1.1)" if not is_dark else "scale(0.95)"
    sun_filter = "drop-shadow(0 0 4px rgba(245, 158, 11, 0.55))" if not is_dark else "none"

    moon_opacity = "1" if is_dark else "0.7"
    moon_transform = "scale(1.1)" if is_dark else "scale(0.95)"
    moon_filter = "drop-shadow(0 0 4px rgba(96, 165, 250, 0.55))" if is_dark else "none"

    font_stack = (
        '"IBM Plex Sans Arabic", "Tajawal", "Segoe UI", Tahoma, Arial, sans-serif'
        if is_ar
        else '"Plus Jakarta Sans", "Inter", "Segoe UI", system-ui, -apple-system, sans-serif'
    )

    css = f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700&family=Tajawal:wght@400;500;700&display=swap');

    html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], [data-testid="stMain"] {{
        font-family: {font_stack} !important;
        font-size: 16px;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
        font-feature-settings: "kern" 1, "liga" 1;
        background-color: {bg_main};
        color: {text_color};
        direction: {direction};
        text-align: {text_align};
    }}
    body, p, label, input, textarea, select, button, li, td, th,
    h1, h2, h3, h4,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] div,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"] *,
    [data-baseweb="select"] *,
    [data-baseweb="menu"] *,
    [data-baseweb="popover"] *,
    [data-tag] *,
    [role="tooltip"] * {{
        font-family: {font_stack} !important;
    }}
    [data-testid="stIconMaterial"], .material-icons, .material-symbols-rounded, .material-symbols-outlined {{
        font-family: "Material Symbols Rounded", "Material Icons", sans-serif !important;
    }}
    code, pre, kbd {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace !important;
    }}

    #MainMenu, footer, header {{ visibility: hidden; }}
    .block-container {{ padding-top: 1.5rem; }}

    /* Keep checkbox labels readable in narrow RTL columns. */
    div[data-testid="stCheckbox"]:not(:has(input[role="switch"])) {{
        width: 100% !important;
    }}
    div[data-testid="stCheckbox"]:not(:has(input[role="switch"])) label {{
        width: 100% !important;
        min-width: 0 !important;
        white-space: normal !important;
        overflow-wrap: anywhere !important;
        align-items: flex-start !important;
        gap: 0.45rem !important;
    }}
    div[data-testid="stCheckbox"]:not(:has(input[role="switch"])) label > div:first-child {{
        flex: 0 0 auto !important;
        margin-top: 0.15rem !important;
    }}

    /* ── Hide 'Press Enter to apply' helper instructions completely ── */
    div[data-testid="InputInstructions"],
    [data-testid="InputInstructions"],
    .stTextInput small,
    .stNumberInput small,
    .stTextArea small,
    small {{
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        max-height: 0 !important;
        font-size: 0 !important;
        line-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        opacity: 0 !important;
    }}

    [data-testid="stSidebar"] {{
        background: {bg_sidebar} !important;
        border-{'left' if is_ar else 'right'}: 1px solid {border_color} !important;
    }}
    [data-testid="stSidebar"] .block-container {{ padding: 1.5rem 1rem; }}

    /* ── High-Specificity Labels & Crisp Typography for Light & Dark Mode ── */
    label,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] span,
    .stTextInput label,
    .stNumberInput label,
    .stSelectbox label,
    .stMultiSelect label,
    .stTextArea label,
    .stCheckbox label span,
    .stRadio label,
    .stRadio label span,
    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"] span,
    .stTabs [data-baseweb="tab"] p,
    div[data-testid="stMarkdownContainer"] h1,
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3,
    div[data-testid="stMarkdownContainer"] h4 {{
        color: {label_color} !important;
        font-family: {font_stack} !important;
        font-weight: 600 !important;
        letter-spacing: {'0px' if is_ar else '-0.01em'} !important;
        line-height: 1.55 !important;
    }}
    [data-testid="stWidgetLabel"] p,
    .stTabs [data-baseweb="tab"] p {{
        font-size: 0.98rem !important;
    }}
    div[data-testid="stMarkdownContainer"] h1 {{ font-size: 1.85rem !important; }}
    div[data-testid="stMarkdownContainer"] h2 {{ font-size: 1.5rem !important; }}
    div[data-testid="stMarkdownContainer"] h3 {{ font-size: 1.24rem !important; }}
    div[data-testid="stMarkdownContainer"] h4 {{ font-size: 1.08rem !important; }}
    div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stMarkdownContainer"] span,
    div[data-testid="stMarkdownContainer"] li,
    div[data-testid="stCaptionContainer"] p {{
        color: {label_color} !important;
        font-family: {font_stack} !important;
        font-size: 0.98rem;
        font-weight: 400;
        line-height: 1.75;
    }}

    /* ── Toggle Row Labels: allow inline color/weight to win ── */
    div[data-testid="stMarkdownContainer"] p[style*="font-weight"] {{
        color: unset !important;
        font-weight: unset !important;
    }}

    /* ── Inputs Styling & Wrappers (High contrast in both Dark & Light Mode) ── */
    div[data-baseweb="input"],
    div[data-baseweb="base-input"],
    div[data-baseweb="textarea"] {{
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        color: {text_color} !important;
        border-radius: 8px !important;
    }}

    .stTextInput > div > div,
    .stNumberInput > div > div,
    .stTextArea > div > div {{
        background-color: {bg_input} !important;
        border-color: {input_border} !important;
        color: {text_color} !important;
        border-radius: 8px !important;
    }}

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    .stSelectbox select,
    div[data-baseweb="select"],
    div[data-baseweb="select"] > div,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {text_color} !important;
        border-radius: 8px !important;
        font-family: {font_stack} !important;
        font-size: 0.98rem !important;
        font-weight: 500 !important;
        text-align: {text_align} !important;
        direction: {direction} !important;
    }}

    /* Streamlit's current select widgets render as React Aria comboboxes.
       Style the actual control so it does not fall back to a white browser button. */
    [data-testid="stSelectbox"] [role="combobox"],
    [data-testid="stMultiSelect"] [role="combobox"],
    [data-testid="stSelectSlider"] [role="combobox"] {{
        box-sizing: border-box !important;
        min-height: 40px !important;
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        font-family: {font_stack} !important;
        font-size: 0.98rem !important;
        font-weight: 500 !important;
        text-align: {text_align} !important;
        direction: {direction} !important;
    }}
    [data-testid="stSelectbox"] div:has(> [role="combobox"]),
    [data-testid="stMultiSelect"] div:has(> [role="combobox"]),
    [data-testid="stSelectSlider"] div:has(> [role="combobox"]) {{
        box-sizing: border-box !important;
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 8px !important;
        box-shadow: none !important;
    }}
    [data-testid="stSelectbox"] > div:has([role="combobox"]),
    [data-testid="stMultiSelect"] > div:has([role="combobox"]),
    [data-testid="stSelectSlider"] > div:has([role="combobox"]) {{
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 8px !important;
        box-shadow: none !important;
    }}
    [data-testid="stSelectbox"] div:has([role="combobox"]),
    [data-testid="stMultiSelect"] div:has([role="combobox"]),
    [data-testid="stSelectSlider"] div:has([role="combobox"]) {{
        background-color: {bg_input} !important;
        border-color: {input_border} !important;
        box-shadow: none !important;
    }}
    /* Keep the multiselect surface dark without painting its label and outer layout wrappers. */
    [data-testid="stMultiSelect"] [role="combobox"],
    [data-testid="stMultiSelect"] [role="combobox"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"],
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
        background-color: {bg_input} !important;
        border-color: {input_border} !important;
        box-shadow: none !important;
    }}
    [data-testid="stSelectbox"] [role="combobox"],
    [data-testid="stMultiSelect"] [role="combobox"],
    [data-testid="stSelectSlider"] [role="combobox"] {{
        border: 0 !important;
        border-radius: 0 !important;
    }}
    /* The arrow/disclosure area is a separate control, excluding tag remove buttons. */
    [data-testid="stSelectbox"] button,
    [data-testid="stMultiSelect"] button:not([data-tag] button):not([data-baseweb="tag"] button),
    [data-testid="stSelectSlider"] button,
    [data-testid="stSelectbox"] [role="button"],
    [data-testid="stMultiSelect"] [role="button"]:not([data-tag] [role="button"]):not([data-tag]):not([data-baseweb="tag"] [role="button"]):not([data-baseweb="tag"]),
    [data-testid="stSelectSlider"] [role="button"] {{
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        border: 0 !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        box-shadow: none !important;
    }}
    [data-testid="stSelectbox"] [role="combobox"] *,
    [data-testid="stMultiSelect"] [role="combobox"] *,
    [data-testid="stSelectSlider"] [role="combobox"] * {{
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
    }}
    [data-testid="stSelectbox"] [role="combobox"] svg,
    [data-testid="stMultiSelect"] [role="combobox"] svg,
    [data-testid="stSelectSlider"] [role="combobox"] svg {{
        fill: {text_color} !important;
        stroke: {text_color} !important;
    }}
    [data-testid="stSelectbox"] [role="combobox"]:focus-visible,
    [data-testid="stMultiSelect"] [role="combobox"]:focus-visible,
    [data-testid="stSelectSlider"] [role="combobox"]:focus-visible {{
        outline: 2px solid #16a34a !important;
        outline-offset: 1px !important;
    }}

    /* Keep every text entry field, including the chat form, on one seamless surface. */
    [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stTextArea"] [data-baseweb="textarea"] {{
        box-sizing: border-box !important;
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 8px !important;
        box-shadow: none !important;
    }}
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {{
        box-sizing: border-box !important;
        background: transparent !important;
        border: 0 !important;
        box-shadow: none !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {text_color} !important;
        text-align: {text_align} !important;
        direction: {direction} !important;
    }}
    [data-testid="stTextArea"] textarea,
    [data-testid="stTextAreaInput"],
    textarea {{
        box-sizing: border-box !important;
        background: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {text_color} !important;
        text-align: {text_align} !important;
        direction: {direction} !important;
    }}

    [role="listbox"],
    [role="option"] {{
        background-color: {bg_input} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
    }}
    [role="option"][aria-selected="true"],
    [role="option"][data-focused="true"] {{
        background-color: {'#2a4a2a' if is_dark else '#e2e8f0'} !important;
    }}

    [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
    [data-testid="stMultiSelect"] div[data-baseweb="select"] > div > div {{
        background-color: {bg_input} !important;
        border: none !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
    }}

    /* Inner text inside inputs, selectboxes, and multiselects */
    div[data-baseweb="input"] input,
    div[data-baseweb="base-input"] input {{
        border: none !important;
        background-color: transparent !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {text_color} !important;
    }}
    div[data-baseweb="textarea"] textarea {{
        border: none !important;
        background-color: {bg_input} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {text_color} !important;
        text-align: {text_align} !important;
        direction: {direction} !important;
    }}
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input {{
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
    }}
    div[data-baseweb="select"] svg {{
        fill: {text_color} !important;
        color: {text_color} !important;
    }}

    /* Placeholder visibility in both themes */
    input::placeholder,
    textarea::placeholder {{
        color: {'#94a3b8' if is_dark else '#64748b'} !important;
        -webkit-text-fill-color: {'#94a3b8' if is_dark else '#64748b'} !important;
        opacity: 1 !important;
    }}

    /* Prevent browser autofill from turning input white with light text */
    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus,
    textarea:-webkit-autofill {{
        -webkit-box-shadow: 0 0 0 1000px {bg_input} inset !important;
        -webkit-text-fill-color: {text_color} !important;
        caret-color: {text_color} !important;
        transition: background-color 5000s ease-in-out 0s;
    }}

    /* Focus state */
    div[data-baseweb="input"]:focus-within,
    div[data-baseweb="base-input"]:focus-within,
    div[data-baseweb="textarea"]:focus-within,
    div[data-baseweb="select"] > div:focus-within {{
        border-color: #16a34a !important;
        box-shadow: 0 0 0 1px #16a34a !important;
    }}

    /* Streamlit native alerts (st.info / st.warning / st.error / st.success) & toasts contrast */
    .stAlert,
    div[data-testid="stAlert"],
    div[data-testid="stAlertContainer"],
    div[data-testid="stAlert"] div[role="alert"],
    div[data-testid="stAlert"] div[role="status"],
    div[data-testid="stNotification"],
    div[data-baseweb="notification"],
    div[data-testid="stToast"] {{
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        color: {text_color} !important;
        border-radius: 8px !important;
    }}
    div[data-testid="stAlert"] {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
    }}
    div[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]),
    div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) div[data-testid="stAlertContainer"] {{
        background: {'#2b1417' if is_dark else '#fef2f2'} !important;
        background-color: {'#2b1417' if is_dark else '#fef2f2'} !important;
        border: 1.5px solid {'#ef4444' if is_dark else '#f87171'} !important;
    }}
    div[data-testid="stAlertContainer"] > div,
    div[data-testid="stAlertContentError"],
    div[data-testid="stAlertContentInfo"],
    div[data-testid="stAlertContentSuccess"],
    div[data-testid="stAlertContentWarning"] {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
    }}
    div[data-testid="stAlert"] *,
    div[data-testid="stAlertContainer"] *,
    div[data-testid="stNotification"] *,
    div[data-baseweb="notification"] *,
    div[data-testid="stToast"] * {{
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
    }}
    div[data-testid="stAlertDynamicIcon"],
    div[data-testid="stAlertDynamicIcon"] * {{
        color: inherit !important;
        -webkit-text-fill-color: initial !important;
    }}

    /* ── Validation Error Tooltips & Hover Tooltips (Dark & Light Mode) ── */
    div[data-baseweb="tooltip"],
    div[data-baseweb="tooltip"] > div,
    div[role="tooltip"],
    div[role="tooltip"] > div,
    div[data-baseweb="popover"]:has([data-testid="stTooltipContent"]),
    div[data-baseweb="popover"]:has(.stTooltipContent),
    [data-testid="stTooltipContent"],
    .stTooltipContent {{
        background: {bg_input} !important;
        background-color: {bg_input} !important;
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 8px !important;
        box-shadow: {'0 10px 26px rgba(0, 0, 0, 0.6)' if is_dark else '0 6px 18px rgba(15, 23, 42, 0.14)'} !important;
        font-family: {font_stack} !important;
        font-size: 0.92rem !important;
        line-height: 1.55 !important;
    }}
    div[data-baseweb="tooltip"] *,
    div[role="tooltip"] *,
    [data-testid="stTooltipContent"] *,
    .stTooltipContent * {{
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        font-family: {font_stack} !important;
    }}
    [data-testid="stTooltipErrorContent"],
    .stTooltipErrorContent,
    div[data-baseweb="tooltip"]:has([data-testid="stTooltipErrorContent"]),
    div[data-baseweb="tooltip"]:has(.stTooltipErrorContent),
    div[role="tooltip"]:has([data-testid="stTooltipErrorContent"]),
    div[role="tooltip"]:has(.stTooltipErrorContent),
    div[data-baseweb="popover"]:has([data-testid="stTooltipErrorContent"]),
    div[data-baseweb="popover"]:has(.stTooltipErrorContent) {{
        background: {'#2b1417' if is_dark else '#fef2f2'} !important;
        background-color: {'#2b1417' if is_dark else '#fef2f2'} !important;
        color: {'#fee2e2' if is_dark else '#7f1d1d'} !important;
        -webkit-text-fill-color: {'#fee2e2' if is_dark else '#7f1d1d'} !important;
        border: 1.5px solid {'#ef4444' if is_dark else '#f87171'} !important;
        border-radius: 8px !important;
    }}
    [data-testid="stTooltipErrorContent"] *,
    .stTooltipErrorContent *,
    div[role="tooltip"]:has([data-testid="stTooltipErrorContent"]) *,
    div[role="tooltip"]:has(.stTooltipErrorContent) * {{
        background: transparent !important;
        background-color: transparent !important;
        color: {'#fee2e2' if is_dark else '#7f1d1d'} !important;
        -webkit-text-fill-color: {'#fee2e2' if is_dark else '#7f1d1d'} !important;
        font-weight: 600 !important;
    }}
    div[data-baseweb="tooltip"] [data-popper-arrow],
    div[data-baseweb="tooltip"] [data-popper-arrow]::before {{
        background: {'#2b1417' if is_dark else '#fef2f2'} !important;
        background-color: {'#2b1417' if is_dark else '#fef2f2'} !important;
    }}

    /* ── Password Field & Visibility Eye Toggle Fix ── */
    .stTextInput input[type="password"] {{
        border: none !important;
        background-color: transparent !important;
        box-shadow: none !important;
        outline: none !important;
    }}
    div[data-baseweb="input"] button,
    div[data-baseweb="base-input"] button,
    .stTextInput button,
    div[data-testid="stTextInput"] button[data-testid="stBaseButton-secondary"] {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: {'#94a3b8' if is_dark else '#475569'} !important;
        padding: 0 8px !important;
        margin: 0 !important;
        min-height: auto !important;
        height: 100% !important;
        width: auto !important;
        cursor: pointer !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        opacity: 0.9 !important;
        transition: all 0.2s ease !important;
    }}
    div[data-baseweb="input"] button:hover,
    div[data-baseweb="base-input"] button:hover,
    .stTextInput button:hover {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        opacity: 1 !important;
    }}
    div[data-baseweb="input"] button svg,
    div[data-baseweb="base-input"] button svg,
    .stTextInput button svg {{
        fill: {'#94a3b8' if is_dark else '#475569'} !important;
        stroke: {'#94a3b8' if is_dark else '#475569'} !important;
        color: {'#94a3b8' if is_dark else '#475569'} !important;
        width: 20px !important;
        height: 20px !important;
        transition: all 0.2s ease !important;
    }}
    div[data-baseweb="input"] button:hover svg,
    div[data-baseweb="base-input"] button:hover svg,
    .stTextInput button:hover svg {{
        fill: #16a34a !important;
        stroke: #16a34a !important;
        color: #16a34a !important;
        transform: scale(1.15) !important;
    }}


    /* ── Checkboxes (Fix black box in Light Mode) ── */
    div[data-testid="stCheckbox"] {{
        background-color: transparent !important;
    }}
    div[data-testid="stCheckbox"]:not(:has(input[role="switch"])) label {{
        color: {label_color} !important;
    }}
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) {{
        background-color: transparent !important;
    }}
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) > div:first-child,
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) span:first-child,
    label[data-baseweb="checkbox"]:not(:has(input[role="switch"])) > span:first-child,
    label[data-baseweb="checkbox"]:not(:has(input[role="switch"])) > div:first-child {{
        background-color: {'#1b2426' if is_dark else '#ffffff'} !important;
        border: 2px solid {'#4ade80' if is_dark else '#cbd5e1'} !important;
        border-radius: 4px !important;
    }}
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])):hover > div:first-child,
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])):hover span:first-child,
    label[data-baseweb="checkbox"]:not(:has(input[role="switch"])):hover > span:first-child {{
        border-color: #16a34a !important;
    }}
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) input:checked + div,
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) input:checked ~ div,
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) input:checked + span,
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) input:checked ~ span,
    label[data-baseweb="checkbox"]:not(:has(input[role="switch"])):has(input:checked) > span:first-child {{
        background-color: #16a34a !important;
        border-color: #16a34a !important;
    }}
    div[data-baseweb="checkbox"]:not(:has(input[role="switch"])) svg {{
        fill: #ffffff !important;
        stroke: #ffffff !important;
    }}

    /* Stepper buttons for number inputs */
    button[data-testid="stNumberInputStepDown"],
    button[data-testid="stNumberInputStepUp"] {{
        color: {text_color} !important;
        background-color: {bg_day} !important;
    }}

    /* Multiselect tags (Streamlit 1.67 uses [data-tag], older versions use [data-baseweb="tag"]) */
    [data-testid="stMultiSelect"] [data-tag],
    [data-baseweb="tag"] {{
        background-color: {'#15803d' if is_dark else '#e2e8f0'} !important;
        color: {'#ffffff' if is_dark else '#1e293b'} !important;
        border-radius: 6px !important;
        padding: 4px 10px !important;
        gap: 6px !important;
        max-width: none !important;
        font-size: 0.92rem !important;
        font-weight: 500 !important;
        border: none !important;
    }}
    [data-testid="stMultiSelect"] [data-tag] span,
    [data-testid="stMultiSelect"] [data-tag] button,
    [data-testid="stMultiSelect"] [data-tag] [role="button"],
    [data-testid="stMultiSelect"] [data-tag] [role="presentation"],
    [data-baseweb="tag"] span,
    [data-baseweb="tag"] button,
    [data-baseweb="tag"] [role="button"],
    [data-baseweb="tag"] [role="presentation"] {{
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: {'#ffffff' if is_dark else '#1e293b'} !important;
        -webkit-text-fill-color: {'#ffffff' if is_dark else '#1e293b'} !important;
        max-width: none !important;
        overflow: visible !important;
        padding: 0 !important;
        min-width: 0 !important;
        width: auto !important;
        height: auto !important;
    }}
    [data-testid="stMultiSelect"] [data-tag] button,
    [data-baseweb="tag"] [role="presentation"],
    [data-baseweb="tag"] button {{
        margin-inline-start: 4px !important;
        flex-shrink: 0 !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    [data-testid="stMultiSelect"] [data-tag] svg,
    [data-baseweb="tag"] svg {{
        fill: none !important;
        stroke: {'#ffffff' if is_dark else '#1e293b'} !important;
        color: {'#ffffff' if is_dark else '#1e293b'} !important;
    }}
    [data-baseweb="tag"] svg {{
        fill: {'#ffffff' if is_dark else '#1e293b'} !important;
    }}

    .nutriai-logo {{
        font-family: {font_stack} !important;
        font-size: 2.05rem;
        font-weight: 700;
        color: {accent_color};
        margin-bottom: 0.25rem;
        letter-spacing: {'0px' if is_ar else '-0.02em'};
    }}
    .nutriai-tagline {{
        font-family: {font_stack} !important;
        font-size: 0.92rem;
        color: {text_muted};
        letter-spacing: {'0.2px' if is_ar else '1.4px'};
        text-transform: {'none' if is_ar else 'uppercase'};
        margin-bottom: 1.2rem;
    }}

    .section-header {{
        font-family: {font_stack} !important;
        font-size: 1.46rem;
        font-weight: 700;
        color: {accent_color};
        margin-bottom: 0.9rem;
        padding-bottom: 0.45rem;
        border-bottom: 1px solid {border_color};
        direction: {direction};
        text-align: {text_align};
        unicode-bidi: plaintext;
    }}

    .info-card {{
        background: {bg_card};
        border: 1px solid {border_color};
        border-radius: 10px;
        padding: 1.15rem 1.3rem;
        margin-bottom: 1rem;
        box-shadow: {'0 2px 8px rgba(0,0,0,0.04)' if not is_dark else 'none'};
        color: {text_color};
        direction: {direction};
        text-align: {text_align};
        font-family: {font_stack} !important;
        font-size: 1.02rem;
        font-weight: 400;
        line-height: 1.85;
        overflow-wrap: anywhere;
    }}

    .day-card {{
        background: {bg_day};
        {day_border}
        border-top: 1px solid {border_color};
        border-bottom: 1px solid {border_color};
        border-{'left' if is_ar else 'right'}: 1px solid {border_color};
        padding: 1.05rem 1.25rem;
        margin-bottom: 0.95rem;
        box-shadow: {'0 2px 6px rgba(0,0,0,0.03)' if not is_dark else 'none'};
        direction: {direction};
        text-align: {text_align};
    }}
    .day-title {{
        font-family: {font_stack} !important;
        color: {accent_color};
        font-size: 1.18rem;
        font-weight: 700;
        margin-bottom: 0.7rem;
    }}

    .meal-row {{
        display: grid;
        grid-template-columns: 5.8rem minmax(0, 1fr) max-content;
        gap: 0.65rem;
        align-items: start;
        margin-bottom: 0.55rem;
        font-family: {font_stack} !important;
        font-size: 1rem;
        font-weight: 400;
        direction: {direction};
        text-align: {text_align};
        line-height: 1.8;
    }}
    .meal-label {{
        color: {accent_color};
        font-weight: 700;
        min-width: 0;
        font-size: 0.92rem;
        text-transform: {'none' if is_ar else 'uppercase'};
        letter-spacing: {'0px' if is_ar else '0.4px'};
        text-align: {text_align};
        white-space: nowrap;
    }}
    .meal-text {{
        color: {text_color};
        font-weight: 400;
        min-width: 0;
        direction: {direction};
        text-align: {text_align};
        unicode-bidi: plaintext;
        overflow-wrap: anywhere;
    }}
    .meal-cal {{
        color: {badge_cal};
        font-size: 0.92rem;
        font-weight: 700;
        white-space: nowrap;
        text-align: {'left' if is_ar else 'right'};
    }}

    .macro-bar {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
        margin: 1rem 0;
        direction: {direction};
        align-items: stretch;
    }}
    .macro-item {{
        min-width: 0;
        min-height: 84px;
        background: {bg_day};
        border: 1px solid {border_color};
        border-radius: 8px;
        padding: 0.75rem 0.6rem;
        text-align: center;
        box-shadow: {'0 2px 6px rgba(0,0,0,0.03)' if not is_dark else 'none'};
        direction: {direction};
    }}
    .macro-value {{
        font-family: {font_stack} !important;
        font-size: 1.24rem;
        font-weight: 700;
        color: {accent_color};
        line-height: 1.4;
        overflow-wrap: anywhere;
    }}
    .macro-label {{
        font-family: {font_stack} !important;
        font-size: 0.9rem;
        color: {text_muted};
        font-weight: 600;
        margin-top: 0.25rem;
    }}
    .macro-footnote {{
        margin: -0.35rem 0 0.85rem;
        color: {text_muted};
        font-size: 0.88rem;
        line-height: 1.65;
        direction: {direction};
        text-align: {text_align};
    }}
    @media (max-width: 760px) {{
        .macro-bar {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        .meal-row {{ grid-template-columns: 4.4rem minmax(0, 1fr); }}
        .meal-cal {{ grid-column: 2; text-align: {text_align}; }}
    }}

    .chat-user {{
        background: {chat_user_bg};
        border: 1px solid {chat_user_brd};
        border-radius: 12px 12px { '12px 2px' if is_ar else '2px 12px' };
        padding: 0.85rem 1.15rem;
        margin: 0.6rem 0 0.6rem { '0' if is_ar else '15%' };
        {margin_side}: { '15%' if is_ar else '0' };
        font-size: 1.02rem;
        line-height: 1.8;
        color: {chat_user_txt};
    }}
    .chat-bot {{
        background: {chat_bot_bg};
        border: 1px solid {chat_bot_brd};
        border-radius: 12px 12px { '2px 12px' if is_ar else '12px 2px' };
        padding: 0.95rem 1.25rem;
        margin: 0.6rem 0 0.6rem { '15%' if is_ar else '0' };
        {margin_side}: { '0' if is_ar else '15%' };
        font-size: 1.02rem;
        line-height: 1.85;
        color: {chat_bot_txt};
    }}
    .chat-user[dir="rtl"], .chat-bot[dir="rtl"] {{
        direction: rtl;
        text-align: right;
    }}
    .chat-user[dir="ltr"], .chat-bot[dir="ltr"] {{
        direction: ltr;
        text-align: left;
    }}
    .chat-bot p {{
        margin: 0.35rem 0;
    }}
    .chat-bot[dir="rtl"] ol, .chat-bot[dir="rtl"] ul {{
        padding-right: 1.5rem;
        padding-left: 0;
        margin: 0.4rem 0;
    }}
    .chat-bot[dir="ltr"] ol, .chat-bot[dir="ltr"] ul {{
        padding-left: 1.5rem;
        padding-right: 0;
        margin: 0.4rem 0;
    }}
    .chat-bot table {{
        width: 100%;
        border-collapse: collapse;
        margin: 0.75rem 0;
        font-size: 0.95rem;
    }}
    .chat-bot th, .chat-bot td {{
        border: 1px solid {border_color};
        padding: 0.5rem 0.7rem;
        text-align: inherit;
    }}
    .chat-bot th {{
        background: rgba(16, 185, 129, 0.14);
        color: {accent_color};
        font-weight: 700;
    }}
    .chat-label {{
        font-size: 0.85rem;
        font-weight: 700;
        color: {accent_color};
        margin-bottom: 0.4rem;
        letter-spacing: 0.3px;
    }}

    /* ── Buttons, Form Submit Buttons & Download Button (Both Themes) ── */
    .stButton > button,
    .stFormSubmitButton > button,
    div[data-testid="stFormSubmitButton"] button,
    .stDownloadButton > button,
    div[data-testid="stDownloadButton"] > button,
    button[data-testid="stBaseButton-secondary"]:not(div[data-baseweb="input"] button):not(div[data-baseweb="base-input"] button):not(.stTextInput button),
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-secondaryFormSubmit"],
    button[data-testid="stBaseButton-primaryFormSubmit"] {{
        background: { '#1b5e20' if is_dark else '#15803d' } !important;
        color: #ffffff !important;
        border: 1px solid { '#2e7d32' if is_dark else '#166534' } !important;
        border-radius: 8px !important;
        font-family: {font_stack} !important;
        font-size: 0.97rem !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.0rem !important;
        transition: all 0.2s !important;
    }}
    .stButton > button *,
    .stFormSubmitButton > button *,
    div[data-testid="stFormSubmitButton"] button *,
    .stDownloadButton > button *,
    div[data-testid="stDownloadButton"] > button *,
    button[data-testid="stBaseButton-primary"] *,
    button[data-testid="stBaseButton-secondaryFormSubmit"] *,
    button[data-testid="stBaseButton-primaryFormSubmit"] * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    [data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] .stButton > button {{
        padding: 0.45rem 0.35rem !important;
        min-width: 0 !important;
    }}
    .stButton > button:hover,
    .stFormSubmitButton > button:hover,
    div[data-testid="stFormSubmitButton"] button:hover,
    .stDownloadButton > button:hover,
    div[data-testid="stDownloadButton"] > button:hover,
    button[data-testid="stBaseButton-secondary"]:not(div[data-baseweb="input"] button):not(div[data-baseweb="base-input"] button):not(.stTextInput button):hover,
    button[data-testid="stBaseButton-primary"]:hover,
    button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
    button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
        background: { '#2e7d32' if is_dark else '#166534' } !important;
        border-color: { '#388e3c' if is_dark else '#14532d' } !important;
        color: #ffffff !important;
    }}
    div[data-testid="stDownloadButton"] {{
        background-color: transparent !important;
    }}


    /* ── NutriAI Premium Toggle Switch Controls (AR/EN & Dark/Light) ── */
    div[data-testid="stCheckbox"]:has(input[role="switch"]),
    div[data-testid="stToggle"] {{
        margin: 0 !important;
        padding: 0 !important;
        width: 100% !important;
        display: flex !important;
        justify-content: center !important;
    }}

    /* Card container directly on the switch toggle label */
    div[data-testid="stCheckbox"]:has(input[role="switch"]) label[data-baseweb="checkbox"],
    div[data-testid="stCheckbox"]:has(input[role="switch"]) label,
    div[data-testid="stToggle"] label[data-baseweb="checkbox"],
    div[data-testid="stToggle"] label,
    label[data-baseweb="checkbox"]:has(input[role="switch"]) {{
        background-color: {bg_input} !important;
        border: 1.5px solid {input_border} !important;
        border-radius: 12px !important;
        min-height: 40px !important;
        height: 40px !important;
        padding: 0 12px !important;
        display: inline-flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 10px !important;
        cursor: pointer !important;
        user-select: none !important;
        box-sizing: border-box !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12) !important;
        transition: border-color 0.2s ease, background-color 0.2s ease, box-shadow 0.2s ease !important;
        width: 100% !important;
        overflow: visible !important;
        direction: ltr !important;
    }}

    div[data-testid="stCheckbox"]:has(input[role="switch"]) label[data-baseweb="checkbox"]:hover,
    div[data-testid="stToggle"] label:hover,
    label[data-baseweb="checkbox"]:has(input[role="switch"]):hover {{
        border-color: #16a34a !important;
        box-shadow: 0 0 0 1px #16a34a !important;
    }}

    div[data-testid="stCheckbox"]:has(input[role="switch"]) label[data-baseweb="checkbox"]:focus-within,
    div[data-testid="stToggle"] label:focus-within,
    label[data-baseweb="checkbox"]:has(input[role="switch"]):focus-within {{
        outline: 2px solid #16a34a !important;
        outline-offset: 1px !important;
    }}

    /* Smooth rounded toggle track */
    div[data-testid="stCheckbox"]:has(input[role="switch"]) label > div:first-child,
    div[data-testid="stToggle"] label > div:first-child,
    label[data-baseweb="checkbox"]:has(input[role="switch"]) > div:first-child {{
        flex-shrink: 0 !important;
        border-radius: 12px !important;
        border: none !important;
        box-shadow: none !important;
        margin: 0 !important;
        transition: background-color 0.2s ease !important;
        background-color: {"#475569" if is_dark else "#CBD5E1"} !important;
    }}

    /* Checked track (NutriAI Green) */
    div[data-testid="stCheckbox"]:has(input[role="switch"]) input:checked ~ div,
    div[data-testid="stToggle"] input:checked ~ div,
    label[data-baseweb="checkbox"]:has(input[role="switch"]) input:checked ~ div {{
        background-color: #16a34a !important;
    }}

    /* White circular thumb knob */
    div[data-testid="stCheckbox"]:has(input[role="switch"]) label[data-baseweb="checkbox"] > div:first-child > div,
    div[data-testid="stToggle"] label > div:first-child > div,
    label[data-baseweb="checkbox"]:has(input[role="switch"]) > div:first-child > div {{
        background-color: #FFFFFF !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3) !important;
    }}

    /* Hide SVGs ONLY on switch toggles (keep checkmarks on regular form checkboxes) */
    div[data-testid="stCheckbox"]:has(input[role="switch"]) svg,
    div[data-testid="stToggle"] svg,
    label[data-baseweb="checkbox"]:has(input[role="switch"]) svg {{
        display: none !important;
    }}

    /* ── 1. Language Toggle: AR (left) and EN (right) ── */
    div[data-testid="stCheckbox"]:has(input[aria-label*="Language"]) label::before,
    div[data-testid="stToggle"]:has(input[aria-label*="Language"]) label::before,
    label[data-baseweb="checkbox"]:has(input[aria-label*="Language"])::before {{
        content: "AR" !important;
        font-size: 0.82rem !important;
        font-weight: {lang_ar_weight} !important;
        color: {lang_ar_color} !important;
        opacity: {lang_ar_opacity} !important;
        letter-spacing: 0.5px !important;
        line-height: 1 !important;
        display: inline-block !important;
        transition: color 0.2s ease, opacity 0.2s ease !important;
    }}

    div[data-testid="stCheckbox"]:has(input[aria-label*="Language"]) label::after,
    div[data-testid="stToggle"]:has(input[aria-label*="Language"]) label::after,
    label[data-baseweb="checkbox"]:has(input[aria-label*="Language"])::after {{
        content: "EN" !important;
        font-size: 0.82rem !important;
        font-weight: {lang_en_weight} !important;
        color: {lang_en_color} !important;
        opacity: {lang_en_opacity} !important;
        letter-spacing: 0.5px !important;
        line-height: 1 !important;
        display: inline-block !important;
        transition: color 0.2s ease, opacity 0.2s ease !important;
    }}

    /* ── 2. Theme Toggle: Sun (left) and Moon (right) ── */
    div[data-testid="stCheckbox"]:has(input[aria-label*="Theme"]) label::before,
    div[data-testid="stToggle"]:has(input[aria-label*="Theme"]) label::before,
    label[data-baseweb="checkbox"]:has(input[aria-label*="Theme"])::before {{
        content: "☀️" !important;
        font-size: 0.95rem !important;
        line-height: 1 !important;
        color: #F59E0B !important;
        opacity: {sun_opacity} !important;
        transform: {sun_transform} !important;
        filter: {sun_filter} !important;
        display: inline-block !important;
        transition: transform 0.2s ease, opacity 0.2s ease !important;
    }}

    div[data-testid="stCheckbox"]:has(input[aria-label*="Theme"]) label::after,
    div[data-testid="stToggle"]:has(input[aria-label*="Theme"]) label::after,
    label[data-baseweb="checkbox"]:has(input[aria-label*="Theme"])::after {{
        content: "🌙" !important;
        font-size: 0.95rem !important;
        line-height: 1 !important;
        color: #60A5FA !important;
        opacity: {moon_opacity} !important;
        transform: {moon_transform} !important;
        filter: {moon_filter} !important;
        display: inline-block !important;
        transition: transform 0.2s ease, opacity 0.2s ease !important;
    }}

    /* Clean standard styling for general selectbox popovers (e.g., AI Provider) */
    div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] [role="listbox"] {{
        background-color: {"#171A20" if is_dark else "#FFFFFF"} !important;
        border: 1px solid {"#303A32" if is_dark else "#E2E8F0"} !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15) !important;
        padding: 4px !important;
    }}
    div[data-baseweb="popover"] li,
    div[data-baseweb="popover"] [role="option"] {{
        background-color: transparent !important;
        color: {"#E5E7EB" if is_dark else "#1F2937"} !important;
        padding: 8px 12px !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
    }}
    div[data-baseweb="popover"] li:hover,
    div[data-baseweb="popover"] [role="option"]:hover {{
        background-color: {"#252B32" if is_dark else "#F1F5F9"} !important;
        color: {"#FFFFFF" if is_dark else "#0F172A"} !important;
    }}
    div[data-baseweb="popover"] li[aria-selected="true"],
    div[data-baseweb="popover"] [role="option"][aria-selected="true"] {{
        background-color: #238636 !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }}

    .disclaimer {{
        background: {disc_bg};
        border: 1px solid {disc_brd};
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        font-size: 0.9rem;
        line-height: 1.7;
        color: {disc_txt};
        margin-top: 1rem;
    }}
</style>"""
    st.markdown(css, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INIT
# ══════════════════════════════════════════════════════════════════════════════

def init_state():
    defaults = {
        "token":             None,
        "username":          None,
        "session_id":        None,
        "sessions":          [],
        "diet_plan":         None,
        "chat_history":      [],
        "page":              "auth",
        "provider":          "offline",
        "lang":              "ar",
        "theme":             "dark",
        "auth_lang_toggle":  False,
        "auth_theme_toggle": True,
        "sb_lang_toggle":    False,
        "sb_theme_toggle":   True,
        "pending_otp_user":  None,
        "pending_otp_email": None,
        "pending_otp_mode":  None,
        "pending_demo_otp":  None,
        "scroll_to_top":     False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

def toggle_language_auth():
    st.session_state.lang = "en" if st.session_state.auth_lang_toggle else "ar"
    st.session_state.sb_lang_toggle = st.session_state.auth_lang_toggle

def toggle_theme_auth():
    st.session_state.theme = "dark" if st.session_state.auth_theme_toggle else "light"
    st.session_state.sb_theme_toggle = st.session_state.auth_theme_toggle

def toggle_language_sb():
    st.session_state.lang = "en" if st.session_state.sb_lang_toggle else "ar"
    st.session_state.auth_lang_toggle = st.session_state.sb_lang_toggle

def toggle_theme_sb():
    st.session_state.theme = "dark" if st.session_state.sb_theme_toggle else "light"
    st.session_state.auth_theme_toggle = st.session_state.sb_theme_toggle

# ══════════════════════════════════════════════════════════════════════════════
# API HELPERS
# ══════════════════════════════════════════════════════════════════════════════

_DIRECT_CLIENT = None
_USE_LOCAL_HTTP = None
def _is_local_http():
    global _USE_LOCAL_HTTP
    if _USE_LOCAL_HTTP is None:
        try:
            r = requests.get(f"{BACKEND_URL}/docs", timeout=0.2)
            _USE_LOCAL_HTTP = (r.status_code == 200)
        except Exception:
            _USE_LOCAL_HTTP = False
    return _USE_LOCAL_HTTP

def _get_direct_client():
    global _DIRECT_CLIENT
    if _DIRECT_CLIENT is None:
        import sys
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        from backend.main import app as _backend_app
        from starlette.testclient import TestClient
        _DIRECT_CLIENT = TestClient(_backend_app, raise_server_exceptions=False)
    return _DIRECT_CLIENT

def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}

def api_post(path, payload, auth=False):
    headers = auth_headers() if auth else {}
    if _is_local_http():
        try:
            r = requests.post(f"{BACKEND_URL}{path}", json=payload, headers=headers, timeout=60)
            return r.json(), r.status_code
        except Exception:
            pass
    try:
        r = _get_direct_client().post(path, json=payload, headers=headers)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": f"Error: {e}"}, 503

def api_get(path, auth=True):
    headers = auth_headers() if auth else {}
    if _is_local_http():
        try:
            r = requests.get(f"{BACKEND_URL}{path}", headers=headers, timeout=15)
            return r.json(), r.status_code
        except Exception:
            pass
    try:
        r = _get_direct_client().get(path, headers=headers)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": f"Error: {e}"}, 503

def api_delete(path):
    headers = auth_headers()
    if _is_local_http():
        try:
            r = requests.delete(f"{BACKEND_URL}{path}", headers=headers, timeout=10)
            return r.json(), r.status_code
        except Exception:
            pass
    try:
        r = _get_direct_client().delete(path, headers=headers)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": f"Error: {e}"}, 503

def _load_sessions():
    data, code = api_get("/sessions")
    if code == 200:
        st.session_state.sessions = data.get("sessions", [])


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 - AUTH PAGE
# ══════════════════════════════════════════════════════════════════════════════

def _localize_error(detail, lang: str) -> str:
    """Translate backend errors, including FastAPI's list-shaped validation errors."""
    if isinstance(detail, list):
        messages = []
        for error in detail:
            if not isinstance(error, dict):
                continue

            message = str(error.get("msg", "")).strip()
            location = error.get("loc", ())
            field = str(location[-1]) if isinstance(location, (list, tuple)) and location else ""
            if not message:
                continue

            if "@gmail.com" in message.lower():
                messages.append("يجب أن ينتهي البريد الإلكتروني بـ @gmail.com." if lang == "ar" else "Email must end with @gmail.com.")
            elif "email" in field.lower() or "email" in message.lower():
                messages.append("البريد الإلكتروني غير صالح." if lang == "ar" else "Invalid email address.")
            elif lang == "ar":
                field_names = {"username": "اسم المستخدم", "password": "كلمة المرور", "email": "البريد الإلكتروني"}
                messages.append(f"{field_names.get(field, 'بيانات التسجيل')}: {message}")
            else:
                messages.append(f"{field}: {message}" if field else message)

        if messages:
            return " ".join(dict.fromkeys(messages))
        return "بيانات التسجيل غير صحيحة." if lang == "ar" else "Invalid registration data."

    if not isinstance(detail, str):
        detail = str(detail)
    if lang != "ar" or not detail:
        return detail
    mapping = {
        "Username already exists": "اسم المستخدم مسجل بالفعل، اختر اسماً آخر.",
        "Invalid username or password": "اسم المستخدم أو كلمة المرور غير صحيحة.",
        "Invalid verification code": "رمز التحقق غير صحيح.",
        "Verification code has expired. Please request a new code.": "انتهت صلاحية رمز التحقق، يرجى طلب رمز جديد.",
        "User not found": "المستخدم غير موجود.",
    }
    return mapping.get(detail, detail)


def render_auth():
    t = T[st.session_state.lang]
    inject_styles(st.session_state.theme, st.session_state.lang)

    # Clean Top Controls Bar for Auth Page (consistent in both AR & EN)
    if st.session_state.lang == "ar":
        c_empty, col_lang, col_theme = st.columns([1.8, 1.1, 1.1])
    else:
        col_theme, col_lang, c_empty = st.columns([1.1, 1.1, 1.8])

    with col_theme:
        st.toggle(
            "Theme",
            key="auth_theme_toggle",
            on_change=toggle_theme_auth,
            label_visibility="collapsed",
        )
    with col_lang:
        st.toggle(
            "Language",
            key="auth_lang_toggle",
            on_change=toggle_language_auth,
            label_visibility="collapsed",
        )

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1.4, 1])
    with c2:
        st.markdown(f'<div class="nutriai-logo" style="text-align:center;">🥗 NutriAI</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nutriai-tagline" style="text-align:center;">{t["tagline"]}</div>', unsafe_allow_html=True)

        if st.session_state.pending_otp_user:
            st.markdown(f"### 🔐 {t['otp_title']}")
            st.write(f"**@{st.session_state.pending_otp_user}** — {t['otp_prompt']}")
            if st.session_state.pending_otp_mode in ("smtp", "gmail_oauth"):
                st.markdown(
                    f'<div class="info-card" style="border-left:4px solid #10b981;">'
                    f'📧 {t["otp_sent_smtp"]} <strong>{st.session_state.pending_otp_email or ""}</strong>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            elif st.session_state.pending_demo_otp:
                st.markdown(
                    f'<div class="info-card" style="border-left:4px solid #10b981;">'
                    f'🔑 {t["otp_sent_demo"]} '
                    f'<span style="display:inline-block;padding:2px 10px;border-radius:6px;background:#10b981;color:#ffffff;font-weight:700;letter-spacing:2px;font-family:monospace;">'
                    f'{st.session_state.pending_demo_otp}'
                    f'</span></div>',
                    unsafe_allow_html=True,
                )

            otp_input = st.text_input(t["otp_code"], max_chars=10, key="otp_verify_input")
            col_v, col_r, col_b = st.columns([2, 1.3, 1])
            with col_v:
                if st.button(t["verify_otp_btn"], use_container_width=True):
                    if not otp_input.strip():
                        st.error(t["fill_all"])
                    else:
                        v_data, v_code = api_post(
                            "/auth/verify-otp",
                            {"username": st.session_state.pending_otp_user, "otp_code": otp_input.strip()},
                        )
                        if v_code == 200:
                            st.session_state.token             = v_data["access_token"]
                            st.session_state.username          = v_data["username"]
                            st.session_state.pending_otp_user  = None
                            st.session_state.pending_otp_email = None
                            st.session_state.pending_otp_mode  = None
                            st.session_state.pending_demo_otp  = None
                            st.session_state.page              = "form"
                            st.session_state.scroll_to_top     = True
                            _load_sessions()
                            st.rerun()
                        else:
                            st.error(_localize_error(v_data.get("detail", "رمز التحقق غير صحيح / Invalid OTP"), st.session_state.lang))
            with col_r:
                if st.button(t["resend_otp_btn"], use_container_width=True):
                    r_data, r_code = api_post("/auth/resend-otp", {"username": st.session_state.pending_otp_user})
                    if r_code == 200:
                        st.session_state.pending_otp_mode  = r_data.get("delivery")
                        st.session_state.pending_otp_email = r_data.get("email")
                        st.session_state.pending_demo_otp  = r_data.get("demo_otp")
                        st.rerun()
                    else:
                        st.error(r_data.get("detail", "تعذر إعادة الإرسال / Resend failed"))
            with col_b:
                if st.button(t["back_to_reg_btn"], use_container_width=True):
                    st.session_state.pending_otp_user  = None
                    st.session_state.pending_otp_email = None
                    st.session_state.pending_otp_mode  = None
                    st.session_state.pending_demo_otp  = None
                    st.rerun()
            return

        tab_login, tab_register = st.tabs([t["login"], t["register"]])

        with tab_login:
            st.markdown("<br>", unsafe_allow_html=True)
            # Clean fields without any transparent placeholders
            username = st.text_input(t["username"], key="login_user")
            password = st.text_input(t["password"], type="password", key="login_pass")
            if st.button(t["login_btn"], use_container_width=True):
                if not username or not password:
                    st.error(t["fill_all"])
                else:
                    data, code = api_post("/auth/login", {"username": username, "password": password})
                    if code == 200:
                        st.session_state.token    = data["access_token"]
                        st.session_state.username = username
                        st.session_state.page     = "form"
                        st.session_state.scroll_to_top = True
                        _load_sessions()
                        st.rerun()
                    elif code == 403:
                        # Account exists but needs email OTP verification
                        r_data, r_code = api_post("/auth/resend-otp", {"username": username})
                        st.session_state.pending_otp_user  = username
                        st.session_state.pending_otp_email = r_data.get("email") if r_code == 200 else None
                        st.session_state.pending_otp_mode  = r_data.get("delivery") if r_code == 200 else None
                        st.session_state.pending_demo_otp  = r_data.get("demo_otp") if r_code == 200 else None
                        st.rerun()
                    else:
                        st.error(_localize_error(data.get("detail", "فشل تسجيل الدخول / Login failed"), st.session_state.lang))

        with tab_register:
            st.markdown("<br>", unsafe_allow_html=True)
            # Clean registration fields without transparent placeholders
            r_user  = st.text_input(t["username"], key="reg_user")
            r_email = st.text_input(t["email"],    key="reg_email")
            r_pass  = st.text_input(t["password"], type="password", key="reg_pass")
            if st.button(t["create_account"], use_container_width=True):
                if not r_user or not r_email or not r_pass:
                    st.error(t["fill_all"])
                else:
                    data, code = api_post("/auth/register", {"username": r_user, "email": r_email, "password": r_pass})
                    if code == 201:
                        if data.get("requires_verification"):
                            st.session_state.pending_otp_user  = r_user
                            st.session_state.pending_otp_email = data.get("email", r_email)
                            st.session_state.pending_otp_mode  = data.get("delivery")
                            st.session_state.pending_demo_otp  = data.get("demo_otp")
                            st.rerun()
                        else:
                            st.success(t["account_created"])
                    else:
                        st.error(_localize_error(data.get("detail", "فشل إنشاء الحساب / Registration failed"), st.session_state.lang))


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 - SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

def render_sidebar():
    t = T[st.session_state.lang]

    with st.sidebar:
        st.markdown('<div class="nutriai-logo" style="font-size:1.4rem">🥗 NutriAI</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="nutriai-tagline" dir="ltr" style="text-transform:none;letter-spacing:0.3px;">@{st.session_state.username}</div>',
            unsafe_allow_html=True,
        )

        # ── Language & Theme Toggle Controls ──
        col_lang, col_theme = st.columns(2)
        with col_lang:
            st.toggle(
                "Language",
                key="sb_lang_toggle",
                on_change=toggle_language_sb,
                label_visibility="collapsed",
            )
        with col_theme:
            st.toggle(
                "Theme",
                key="sb_theme_toggle",
                on_change=toggle_theme_sb,
                label_visibility="collapsed",
            )

        st.divider()

        # ── AI Provider Selectbox ──
        provider_options = ["offline", "groq", "openrouter"]
        current_idx = provider_options.index(st.session_state.provider) if st.session_state.provider in provider_options else 0
        st.session_state.provider = st.selectbox(
            t["ai_provider"],
            provider_options,
            index=current_idx,
            format_func=lambda p: {
                "offline": "⚡ محرك محلي بدون إنترنت (Offline)",
                "groq": "سحابة Groq Cloud",
                "openrouter": "سحابة OpenRouter Cloud",
            }.get(p, p) if st.session_state.lang == "ar" else {
                "offline": "⚡ Offline Engine (No Internet)",
                "groq": "Groq Cloud",
                "openrouter": "OpenRouter Cloud",
            }.get(p, p),
        )

        st.divider()

        # ── New Diet Plan Button ──
        if st.button(t["new_plan"], use_container_width=True):
            data, code = api_post("/sessions/new", {}, auth=True)
            if code == 200:
                st.session_state.session_id   = data["session_id"]
                st.session_state.diet_plan    = None
                st.session_state.chat_history = []
                st.session_state.page         = "form"
                st.session_state.scroll_to_top = True
                _load_sessions()
                st.rerun()
            else:
                st.error("تعذر إنشاء جلسة جديدة / Could not create session")

        # ── Previous Plans List (Restores both plan and chat from SQLite) ──
        st.markdown(f"**{t['previous_plans']}**")
        _load_sessions()

        if not st.session_state.sessions:
            st.caption("لا توجد خطط سابقة محفوظة بعد." if st.session_state.lang == "ar" else "No saved previous plans yet.")

        for s in st.session_state.sessions:
            sid     = s["session_id"]
            created = s["created_at"][:10]
            has_p   = s.get("has_plan", False)
            icon    = "🥗" if has_p else "📝"

            col_pill, col_del = st.columns([4.4, 1.3])
            with col_pill:
                btn_lbl = f"{icon} {created} ({sid[-4:]})"
                if st.button(btn_lbl, key=f"sess_{sid}", use_container_width=True):
                    # Fetch full session data including diet_plan and messages
                    data, code = api_get(f"/sessions/{sid}")
                    if code == 200:
                        st.session_state.session_id   = sid
                        st.session_state.diet_plan    = data.get("diet_plan")
                        st.session_state.chat_history = [
                            m for m in data.get("history", []) if m["role"] != "system"
                        ]
                        st.session_state.page = "chat" if st.session_state.diet_plan else "form"
                        st.session_state.scroll_to_top = True
                        st.rerun()
            with col_del:
                if st.button("✕", key=f"del_{sid}"):
                    api_delete(f"/sessions/{sid}")
                    if st.session_state.session_id == sid:
                        st.session_state.session_id   = None
                        st.session_state.diet_plan    = None
                        st.session_state.chat_history = []
                        st.session_state.page         = "form"
                    _load_sessions()
                    st.rerun()

        st.divider()

        # Clean sidebar logout button (database box removed as requested)
        if st.button(t["logout"], use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init_state()
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3 - DIET PROFILE FORM
# ══════════════════════════════════════════════════════════════════════════════

def render_form():
    t = T[st.session_state.lang]

    st.markdown(f'<div class="section-header">{t["profile_title"]}</div>', unsafe_allow_html=True)
    st.markdown(t["profile_desc"])
    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    age    = c1.number_input(t["age"],    min_value=10,  max_value=100, value=30)
    height = c2.number_input(t["height"], min_value=100, max_value=250, value=170)
    weight = c3.number_input(t["weight"], min_value=30,  max_value=300, value=75)
    gender = c4.selectbox(t["gender"], ["Male", "Female"], format_func=lambda g: t["male"] if g == "Male" else t["female"])

    c5, c6 = st.columns(2)
    activity = c5.selectbox(
        t["activity"],
        ["sedentary", "light", "moderate", "active", "very_active"],
        format_func=lambda x: {
            "sedentary":   t["act_sedentary"],
            "light":       t["act_light"],
            "moderate":    t["act_moderate"],
            "active":      t["act_active"],
            "very_active": t["act_very_active"],
        }[x]
    )
    goal = c6.selectbox(
        t["goal"],
        ["lose_weight", "maintain", "gain_muscle"],
        format_func=lambda x: {
            "lose_weight": t["goal_lose"],
            "maintain":    t["goal_maintain"],
            "gain_muscle": t["goal_muscle"],
        }[x]
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="section-header" style="font-size:1.1rem">{t["medical_header"]}</div>', unsafe_allow_html=True)
    mc1, mc2 = st.columns(2)
    diabetes         = mc1.checkbox(t["diabetes"])
    hypertension     = mc2.checkbox(t["hypertension"])
    mc3, mc4 = st.columns(2)
    high_cholesterol = mc3.checkbox(t["cholesterol"])
    thyroid          = mc4.checkbox(t["thyroid"])
    # Clean input without transparent placeholder
    other_conditions = st.text_input(t["other_medical"])

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="section-header" style="font-size:1.1rem">{t["allergies_header"]}</div>', unsafe_allow_html=True)
    allergies_options = [
        "المكسرات (Nuts)", "المأكولات البحرية (Shellfish)", "البيض (Eggs)",
        "الصويا (Soy)", "الأسماك (Fish)", "السمسم (Sesame)", "الفول السوداني (Peanuts)"
    ] if st.session_state.lang == "ar" else ["Nuts", "Shellfish", "Eggs", "Soy", "Fish", "Sesame", "Peanuts"]

    allergies = st.multiselect(t["food_allergies"], allergies_options, placeholder=t["choose_options"])
    custom_allergy = st.text_input(t["other_allergies"])
    if custom_allergy:
        allergies += [a.strip() for a in custom_allergy.split(",")]

    il1, il2 = st.columns(2)
    lactose = il1.checkbox(t["lactose"])
    gluten  = il2.checkbox(t["gluten"])
    other_intolerances = st.text_input(t["other_intolerances"])

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="section-header" style="font-size:1.1rem">{t["diet_meds_header"]}</div>', unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    diet_type = d1.selectbox(
        t["diet_pref"],
        ["regular", "vegetarian", "vegan", "keto"],
        format_func=lambda x: {
            "regular":    t["diet_regular"],
            "vegetarian": t["diet_veg"],
            "vegan":      t["diet_vegan"],
            "keto":       t["diet_keto"],
        }[x]
    )
    medications   = d2.text_input(t["medications"])
    special_notes = st.text_area(t["special_notes"], height=80)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(t["generate_btn"], use_container_width=True):
        if not st.session_state.session_id:
            data, code = api_post("/sessions/new", {}, auth=True)
            if code != 200:
                st.error("تعذر إنشاء الجلسة / Could not create session")
                return
            st.session_state.session_id = data["session_id"]

        profile = {
            "age": age, "gender": gender.lower(),
            "height_cm": height, "weight_kg": weight,
            "activity_level": activity, "goal": goal,
            "diabetes": diabetes, "hypertension": hypertension,
            "high_cholesterol": high_cholesterol, "thyroid_disorder": thyroid,
            "other_conditions": other_conditions, "allergies": allergies,
            "lactose_intolerance": lactose, "gluten_intolerance": gluten,
            "other_intolerances": other_intolerances,
            "medications": medications, "diet_type": diet_type,
            "special_notes": special_notes,
        }

        with st.spinner(t["analyzing"]):
            data, code = api_post("/diet/generate", {
                "session_id": st.session_state.session_id,
                "profile":    profile,
                "provider":   st.session_state.provider,
                "language":   st.session_state.lang,
            }, auth=True)

        if code == 200:
            st.session_state.diet_plan = data["diet_plan"]
            # Fetch newly initialized assistant message
            hist_data, _ = api_get(f"/chat/history/{st.session_state.session_id}")
            st.session_state.chat_history = [
                m for m in hist_data.get("history", []) if m["role"] != "system"
            ]
            st.session_state.page = "chat"
            st.session_state.scroll_to_top = True
            _load_sessions()
            st.rerun()
        else:
            st.error(f"Error: {data.get('detail', 'Generation failed')}")


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 4 - DIET PLAN DISPLAY
# ══════════════════════════════════════════════════════════════════════════════

def render_diet_plan(plan: dict):
    t = T[st.session_state.lang]
    direction = "rtl" if st.session_state.lang == "ar" else "ltr"
    accent_color = "#a8d5a2" if st.session_state.theme == "dark" else "#15803d"

    st.markdown(f'<div class="section-header">{t["plan_title"]}</div>', unsafe_allow_html=True)

    summary_text = plan.get("user_profile_summary", "")
    if summary_text:
        st.markdown(
            f'<div class="info-card" dir="{direction}"><b>📌</b> {html.escape(str(summary_text))}</div>',
            unsafe_allow_html=True,
        )

    macros = plan.get("macros", {})
    daily_cal = str(plan.get("daily_calories", "—"))
    daily_cal_match = re.search(r"\d[\d,]*", daily_cal)
    daily_cal_value = daily_cal_match.group(0) if daily_cal_match else daily_cal.split("(", 1)[0].strip()
    daily_cal_detail_match = re.search(r"\(([^()]*)\)", daily_cal)
    daily_cal_detail = daily_cal_detail_match.group(1).strip() if daily_cal_detail_match else ""
    st.markdown(
        f'<div class="macro-bar">'
        f'<div class="macro-item"><div class="macro-value">{html.escape(daily_cal_value)}</div><div class="macro-label">{t["cals_day"]}</div></div>'
        f'<div class="macro-item"><div class="macro-value">{html.escape(str(macros.get("protein", "—")))}</div><div class="macro-label">{t["protein"]}</div></div>'
        f'<div class="macro-item"><div class="macro-value">{html.escape(str(macros.get("carbs", "—")))}</div><div class="macro-label">{t["carbs"]}</div></div>'
        f'<div class="macro-item"><div class="macro-value">{html.escape(str(macros.get("fat", "—")))}</div><div class="macro-label">{t["fat"]}</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if daily_cal_detail:
        st.markdown(f'<div class="macro-footnote" dir="{direction}">{html.escape(daily_cal_detail)}</div>', unsafe_allow_html=True)

    adjustments = plan.get("medical_adjustments", [])
    if adjustments:
        adj_html = "<br>".join([f'<span dir="{direction}">• {html.escape(str(a))}</span>' for a in adjustments])
        st.markdown(
            f'<div class="info-card" dir="{direction}" style="font-size:0.96rem; font-weight:400;">'
            f'<b>{t["medical_notes"]}:</b><br>{adj_html}</div>',
            unsafe_allow_html=True,
        )

    meal_plan = plan.get("meal_plan", [])
    if meal_plan:
        left_html  = ""
        right_html = ""

        meal_labels = {
            "breakfast": t["breakfast"],
            "lunch":     t["lunch"],
            "dinner":    t["dinner"],
            "snack":     t["snack"],
        }

        for i, day_data in enumerate(meal_plan):
            meals     = day_data.get("meals", {})
            day_title = day_data.get("day", f"اليوم {i + 1}" if st.session_state.lang == "ar" else f"Day {i + 1}")

            meals_html = ""
            for meal_key in ["breakfast", "lunch", "dinner", "snack"]:
                m = meals.get(meal_key, {})
                if m:
                    label = meal_labels.get(meal_key, meal_key)
                    cal_str = m.get("calories", "")
                    note_str = str(m.get("notes", ""))
                    note_safe = html.escape(note_str)
                    note_badge = f'<br><span style="font-size:0.75rem; color:{accent_color}; font-weight:600; background:rgba(46,125,50,0.12); padding:2px 8px; border-radius:4px; display:inline-block; margin-top:3px;">✨ {note_safe}</span>' if (note_str and any(k in note_str for k in ["طلبك", "استبدال", "معدل", "تبديل"])) else ""
                    meals_html += (
                        f'<div class="meal-row">'
                        f'<span class="meal-label">{html.escape(str(label))}</span>'
                        f'<span class="meal-text">{html.escape(str(m.get("meal", "")))}{note_badge}</span>'
                        f'<span class="meal-cal">{html.escape(str(cal_str))}</span>'
                        f'</div>'
                    )

            card = f'<div class="day-card" dir="{direction}"><div class="day-title">{html.escape(str(day_title))}</div>{meals_html}</div>'

            if i % 2 == 0:
                left_html += card
            else:
                right_html += card

        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown(left_html,  unsafe_allow_html=True)
        with col_right:
            st.markdown(right_html, unsafe_allow_html=True)



    st.markdown("<br>", unsafe_allow_html=True)

    # ── Official PDF Download Button (Generates a clean clinical PDF, not raw code) ──
    try:
        from frontend.pdf_export import generate_diet_pdf
        pdf_data = generate_diet_pdf(plan, username=st.session_state.username or "User", language=st.session_state.lang)
        st.download_button(
            label=t["download_pdf"],
            data=pdf_data,
            file_name=f"NutriAI_Diet_Plan_{st.session_state.username}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as err:
        st.error(f"خطأ أثناء توليد ملف PDF: {err}")


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 5 - CHAT INTERFACE
# ══════════════════════════════════════════════════════════════════════════════

def _format_chat_message(text: str) -> tuple[str, str]:
    """Convert markdown message text to safe HTML and detect RTL/LTR direction."""
    is_rtl_msg = bool(re.search(r"[\u0600-\u06FF]", text or ""))
    msg_dir = "rtl" if is_rtl_msg else "ltr"
    safe_text = html.escape(text or "")
    rendered = md_lib.markdown(safe_text, extensions=["tables", "fenced_code", "nl2br"])
    return msg_dir, rendered


def _scroll_view_to_top():
    """Reset the Streamlit page scroll after the active view changes."""
    components.html(
        """
        <script>
        const scrollToTop = () => {
          try {
            const win = window.parent;
            const doc = win.document;
            const targets = [
              win,
              doc.documentElement,
              doc.body,
              doc.querySelector('[data-testid="stAppViewContainer"]'),
              doc.querySelector('[data-testid="stMain"]'),
              doc.querySelector('[data-testid="stMainBlockContainer"]'),
              doc.querySelector('section.main'),
            ].filter(Boolean);
            for (const target of targets) {
              if (typeof target.scrollTo === 'function') {
                target.scrollTo({ top: 0, left: 0, behavior: 'instant' });
              }
              if ('scrollTop' in target) target.scrollTop = 0;
            }
          } catch (_) {}
        };
        scrollToTop();
        const win = window.parent;
        [0, 80, 200, 450, 800, 1200, 1800].forEach((delay) => {
          win.setTimeout(() => win.requestAnimationFrame(scrollToTop), delay);
        });
        </script>
        """,
        height=1,
    )


def render_chat():
    t = T[st.session_state.lang]

    if st.session_state.diet_plan:
        render_diet_plan(st.session_state.diet_plan)
    else:
        st.info(t["no_plan"])
        if st.button(t["back_to_form"]):
            st.session_state.page = "form"
            st.session_state.scroll_to_top = True
            st.rerun()

    st.divider()

    st.markdown(f'<div class="section-header">{t["chat_title"]}</div>', unsafe_allow_html=True)
    st.markdown(t["chat_desc"])

    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            u_dir, u_html = _format_chat_message(msg["content"])
            st.markdown(
                f'<div class="chat-user" dir="{u_dir}"><div class="chat-label">{t["you"]}</div>{u_html}</div>',
                unsafe_allow_html=True,
            )
        elif msg["role"] == "assistant":
            b_dir, b_html = _format_chat_message(msg["content"])
            st.markdown(
                f'<div class="chat-bot" dir="{b_dir}"><div class="chat-label">{t["assistant"]}</div>{b_html}</div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Quick Suggestion Chips ──
    suggested_prompts = [
        ("💡 وجبات اليوم الأول", "وجبات اليوم الأول إيه في خطتي؟") if st.session_state.lang == "ar" else ("💡 Day 1 Meals", "What are my Day 1 meals?"),
        ("🥩 احتياجي من البروتين", "البروتين محدد بكام جرام في خطتي؟") if st.session_state.lang == "ar" else ("🥩 Protein Target", "How much protein is in my plan?"),
        ("🍗 بدائل صدور الدجاج", "ممكن أبدل الفراخ بإيه لو مش عايز دجاج؟") if st.session_state.lang == "ar" else ("🍗 Chicken Substitutes", "What can I replace chicken breast with?"),
        ("☕ هل القهوة مسموحة؟", "هو أنا ممكن أشرب قهوة في الدايت؟") if st.session_state.lang == "ar" else ("☕ Coffee in Diet", "Can I drink coffee on this diet?"),
    ]

    col_chips = st.columns(len(suggested_prompts))
    for idx, (label_chip, prompt_text) in enumerate(suggested_prompts):
        with col_chips[idx]:
            if st.button(label_chip, key=f"chip_{idx}", use_container_width=True):
                with st.spinner("..."):
                    data, code = api_post("/chat", {
                        "session_id": st.session_state.session_id,
                        "message":    prompt_text,
                        "provider":   st.session_state.provider,
                    }, auth=True)
                if code == 200:
                    st.session_state.chat_history = [
                        m for m in data.get("history", []) if m["role"] != "system"
                    ]
                    if data.get("diet_plan"):
                        st.session_state.diet_plan = data["diet_plan"]
                    if data.get("plan_updated"):
                        st.toast("✅ تم تحديث جداول الخطة الغذائية فوراً!" if st.session_state.lang == "ar" else "✅ Meal plan tables updated!", icon="🥗")
                    st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Interactive Form Chat Input (Press Enter or click Send, clears automatically) ──
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input(
            "Chat Input",
            placeholder="اكتب استفسارك هنا واضغط Enter... (مثال: هل يمكن استبدال الأرز بالبطاطا؟)" if st.session_state.lang == "ar" else "Type your question and press Enter...",
            label_visibility="collapsed",
        )
        c_send, c_clear = st.columns([4, 1])
        with c_send:
            submitted = st.form_submit_button(t["send"], use_container_width=True)
        with c_clear:
            clear_btn = st.form_submit_button(t["clear"], use_container_width=True)

        if submitted and user_input.strip():
            if not st.session_state.session_id:
                st.error("لا توجد جلسة نشطة / No active session.")
            else:
                with st.spinner("🧠 NutriAI..."):
                    data, code = api_post("/chat", {
                        "session_id": st.session_state.session_id,
                        "message":    user_input.strip(),
                        "provider":   st.session_state.provider,
                    }, auth=True)
                if code == 200:
                    st.session_state.chat_history = [
                        m for m in data.get("history", []) if m["role"] != "system"
                    ]
                    if data.get("diet_plan"):
                        st.session_state.diet_plan = data["diet_plan"]
                    if data.get("plan_updated"):
                        st.toast("✅ تم تحديث جداول الخطة الغذائية فوراً!" if st.session_state.lang == "ar" else "✅ Meal plan tables updated!", icon="🥗")
                    st.rerun()
                else:
                    st.error(data.get("detail", "فشل إرسال الرسالة / Chat failed"))
        elif clear_btn:
            st.session_state.chat_history = []
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN ROUTER
# ══════════════════════════════════════════════════════════════════════════════

def main():
    inject_styles(st.session_state.theme, st.session_state.lang)

    if not st.session_state.token:
        render_auth()
        return

    render_sidebar()

    if st.session_state.page == "form":
        render_form()
    elif st.session_state.page == "chat":
        render_chat()
    else:
        render_form()

    if st.session_state.pop("scroll_to_top", False):
        _scroll_view_to_top()

if __name__ == "__main__":
    main()
