import streamlit as st
import pandas as pd
# =====================================
# إعداد الصفحة
# =====================================
st.set_page_config(
    page_title="AI Career Navigator",
    page_icon="🤖",
    layout="wide"
)
# =====================================
# تنسيق الموقع
# =====================================
st.markdown("""
<style>
.main {
    background-color: #F8FAFC;
}
h1 {
    color: #1E3A8A;
    text-align: center;
}
h2, h3 {
    color: #2563EB;
}
[data-testid="stSidebar"] {
    background-color: #E0F2FE;
}
div[data-testid="metric-container"] {
    background-color: white;
    border: 2px solid #DBEAFE;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)
# =====================================
# قراءة البيانات
# =====================================
df = pd.read_csv("ai_jobs_market_2025_2026.csv")
# =====================================
# العنوان
# =====================================
st.title("🤖 بوابة استكشاف وظائف الذكاء الاصطناعي")
st.caption(
    "اكتشف الوظائف المناسبة لك حسب الخبرة والمؤهل والدولة ومتوسط الرواتب."
)
# =====================================
# الفلاتر
# =====================================
st.sidebar.header("🎯 خيارات التصفية")
exp_filter = st.sidebar.selectbox(
    "اختر مستوى الخبرة",
    ["الكل"] + sorted(df["experience_level"].unique())
)
education_filter = st.sidebar.selectbox(
    "اختر المؤهل",
    ["الكل"] + sorted(df["education_required"].unique())
)
country_filter = st.sidebar.selectbox(
    "اختر الدولة",
    ["الكل"] + sorted(df["country"].unique())
)
job_search = st.sidebar.text_input(
    "🔍 ابحث عن وظيفة"
)
filtered_df = df.copy()
if exp_filter != "الكل":
    filtered_df = filtered_df[
        filtered_df["experience_level"] == exp_filter
    ]
if education_filter != "الكل":
    filtered_df = filtered_df[
        filtered_df["education_required"] == education_filter
    ]
if country_filter != "الكل":
    filtered_df = filtered_df[
        filtered_df["country"] == country_filter
    ]
if job_search:
    filtered_df = filtered_df[
        filtered_df["job_title"].str.contains(
            job_search,
            case=False,
            na=False
        )
    ]
# =====================================
# المؤشرات الرئيسية
# =====================================
st.subheader("📌 نظرة عامة")
col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "عدد الوظائف",
    len(filtered_df)
)
col2.metric(
    "متوسط الراتب",
    f"${filtered_df['annual_salary_usd'].mean():,.0f}"
)
col3.metric(
    "أعلى راتب",
    f"${filtered_df['annual_salary_usd'].max():,.0f}"
)
col4.metric(
    "عدد الدول",
    filtered_df["country"].nunique()
)
# =====================================
# التبويبات
# =====================================
tab1, tab2, tab3 = st.tabs(
    [
        "📊 التحليلات",
        "💼 الوظائف المناسبة",
        "💰 الرواتب"
    ]
)
# =====================================
# تبويب التحليلات
# =====================================
with tab1:
    st.subheader("📊 أكثر الوظائف طلباً")
    top_jobs = (
        filtered_df["job_title"]
        .value_counts()
        .head(10)
    )
    st.bar_chart(top_jobs)
    st.subheader("📝 ملخص تنفيذي")
    if len(filtered_df) > 0:
        most_common_job = (
            filtered_df["job_title"]
            .value_counts()
            .idxmax()
        )
        avg_salary = (
            filtered_df["annual_salary_usd"]
            .mean()
        )
        top_country = (
            filtered_df.groupby("country")[
                "annual_salary_usd"
            ]
            .mean()
            .idxmax()
        )
        st.success(
            f"""
            الوظيفة الأكثر طلباً: {most_common_job}
            متوسط الراتب: ${avg_salary:,.0f}
            الدولة الأعلى في متوسط الرواتب: {top_country}
            """
        )
# =====================================
# تبويب الوظائف المناسبة
# =====================================
with tab2:
    st.subheader("🎯 أفضل الوظائف المناسبة")
    recommended_jobs = filtered_df[
        [
            "job_title",
            "experience_level",
            "education_required",
            "annual_salary_usd",
            "country"
        ]
    ].sort_values(
        by="annual_salary_usd",
        ascending=False
    ).head(10)
    st.dataframe(
        recommended_jobs,
        use_container_width=True
    )
    if st.button("🚀 اعرض أفضل وظيفة لي"):
        if len(filtered_df) > 0:
            best_job = (
                filtered_df.groupby("job_title")
                .agg(
                    متوسط_الراتب=(
                        "annual_salary_usd",
                        "mean"
                    ),
                    عدد_الفرص=(
                        "job_title",
                        "count"
                    )
                )
                .sort_values(
                    by=[
                        "متوسط_الراتب",
                        "عدد_الفرص"
                    ],
                    ascending=False
                )
                .head(1)
            )
            job_name = best_job.index[0]
            avg_salary = (
                best_job["متوسط_الراتب"]
                .iloc[0]
            )
            job_count = (
                best_job["عدد_الفرص"]
                .iloc[0]
            )
            st.success(
                f"✅ أفضل وظيفة مقترحة لك هي: {job_name}"
            )
            c1, c2 = st.columns(2)
            c1.metric(
                "متوسط الراتب",
                f"${avg_salary:,.0f}"
            )
            c2.metric(
                "عدد الفرص",
                int(job_count)
            )
# =====================================
# تبويب الرواتب
# =====================================
with tab3:
    st.subheader("💰 متوسط الراتب حسب الخبرة")
    salary_by_exp = (
        filtered_df.groupby(
            "experience_level"
        )["annual_salary_usd"]
        .mean()
    )
    st.bar_chart(salary_by_exp)
    st.subheader("🎓 متوسط الراتب حسب المؤهل")
    salary_by_edu = (
        filtered_df.groupby(
            "education_required"
        )["annual_salary_usd"]
        .mean()
    )
    st.bar_chart(salary_by_edu)
    st.subheader("🌍 متوسط الراتب حسب الدولة")
    salary_by_country = (
        filtered_df.groupby(
            "country"
        )["annual_salary_usd"]
        .mean()
        .sort_values(
            ascending=False
        )
        .head(10)
    )
    st.bar_chart(
        salary_by_country
    )
# =====================================
# ملاحظة للمستخدم
# =====================================
st.divider()
st.info(
    "💡 استخدم الفلاتر والبحث للوصول إلى أفضل فرص الذكاء الاصطناعي المناسبة لك."
)