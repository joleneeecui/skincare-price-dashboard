import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="美妝競品價格監控儀表板 | Competitor Price Intelligence",
    page_icon="💄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("competitor_prices.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.title("🔍 篩選條件")
st.sidebar.markdown("---")

# Brand filter
all_brands = sorted(df["brand"].unique())
selected_brands = st.sidebar.multiselect(
    "選擇品牌",
    options=all_brands,
    default=all_brands
)

# Date range
min_date = df["date"].min().date()
max_date = df["date"].max().date()
date_range = st.sidebar.date_input(
    "日期範圍",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Channel filter
all_channels = sorted(df["channel"].unique())
selected_channels = st.sidebar.multiselect(
    "銷售通路",
    options=all_channels,
    default=all_channels
)

# Apply filters
if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

mask = (
    (df["brand"].isin(selected_brands)) &
    (df["date"].dt.date >= start_date) &
    (df["date"].dt.date <= end_date) &
    (df["channel"].isin(selected_channels))
)
filtered_df = df.loc[mask].copy()

# -----------------------------
# Header
# -----------------------------
st.title("💄 美妝競品價格與促銷監控儀表板")
st.markdown("""
**Competitor Price Intelligence Dashboard for Skincare Brands**  
幫助行銷人員快速掌握競品定價策略、促銷頻率與價格走勢，輔助制定更精準的定價與促銷決策。
""")
st.markdown("---")

# -----------------------------
# KPI Cards
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

avg_price = filtered_df["promo_price"].mean()
promo_rate = filtered_df["is_promotion"].mean() * 100
biggest_discount = filtered_df["discount_rate"].max() * 100
most_aggressive = (
    filtered_df.groupby("brand")["is_promotion"]
    .mean()
    .sort_values(ascending=False)
    .index[0] if not filtered_df.empty else "-"
)

with col1:
    st.metric("平均成交價 (TWD)", f"${avg_price:,.0f}")

with col2:
    st.metric("促銷活動占比", f"{promo_rate:.1f}%")

with col3:
    st.metric("最大折扣幅度", f"{biggest_discount:.0f}%")

with col4:
    st.metric("最積極促銷品牌", most_aggressive)

st.markdown("---")

# -----------------------------
# Row 1: Price Trend + Promo Frequency
# -----------------------------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📈 價格走勢比較")
    # Average promo price by date and brand
    trend_df = (
        filtered_df.groupby(["date", "brand"])["promo_price"]
        .mean()
        .reset_index()
    )
    fig_trend = px.line(
        trend_df,
        x="date",
        y="promo_price",
        color="brand",
        markers=False,
        labels={"promo_price": "平均成交價 (TWD)", "date": "日期", "brand": "品牌"}
    )
    fig_trend.update_layout(height=400, legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    st.subheader("🎯 各品牌促銷頻率")
    promo_freq = (
        filtered_df.groupby("brand")["is_promotion"]
        .mean()
        .sort_values(ascending=True)
        .reset_index()
    )
    promo_freq["promo_rate"] = promo_freq["is_promotion"] * 100
    fig_promo = px.bar(
        promo_freq,
        x="promo_rate",
        y="brand",
        orientation="h",
        text=promo_freq["promo_rate"].round(1).astype(str) + "%",
        labels={"promo_rate": "促銷天數占比 (%)", "brand": "品牌"},
        color="promo_rate",
        color_continuous_scale="RdYlGn_r"
    )
    fig_promo.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig_promo, use_container_width=True)

# -----------------------------
# Row 2: Discount Distribution + Channel
# -----------------------------
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("💸 折扣幅度分布")
    promo_only = filtered_df[filtered_df["is_promotion"] == True]
    if not promo_only.empty:
        fig_disc = px.histogram(
            promo_only,
            x="discount_rate",
            nbins=10,
            labels={"discount_rate": "折扣率", "count": "次數"},
            color_discrete_sequence=["#FF6B6B"]
        )
        fig_disc.update_layout(height=350)
        st.plotly_chart(fig_disc, use_container_width=True)
    else:
        st.info("目前篩選條件下沒有促銷資料")

with col_b:
    st.subheader("🛒 各通路平均價格")
    channel_price = (
        filtered_df.groupby("channel")["promo_price"]
        .mean()
        .sort_values()
        .reset_index()
    )
    fig_channel = px.bar(
        channel_price,
        x="channel",
        y="promo_price",
        text=channel_price["promo_price"].round(0),
        labels={"promo_price": "平均成交價 (TWD)", "channel": "通路"},
        color="promo_price",
        color_continuous_scale="Blues"
    )
    fig_channel.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig_channel, use_container_width=True)

# -----------------------------
# Product Level Comparison Table
# -----------------------------
st.subheader("📋 產品價格總覽（最新一日）")

latest_date = filtered_df["date"].max()
latest_df = filtered_df[filtered_df["date"] == latest_date].copy()

# Pivot for nicer view
summary = (
    latest_df.groupby(["brand", "product"])
    .agg(
        牌價=("list_price", "mean"),
        成交價=("promo_price", "mean"),
        折扣率=("discount_rate", "mean"),
        是否促銷=("is_promotion", "max")
    )
    .reset_index()
    .sort_values(["brand", "成交價"])
)

summary["折扣率"] = (summary["折扣率"] * 100).round(1).astype(str) + "%"
summary["是否促銷"] = summary["是否促銷"].map({True: "✅ 促銷中", False: "—"})
summary["牌價"] = summary["牌價"].round(0).astype(int)
summary["成交價"] = summary["成交價"].round(0).astype(int)

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

# -----------------------------
# Simple Insights
# -----------------------------
st.markdown("---")
st.subheader("💡 行銷洞察建議（自動生成）")

if not filtered_df.empty:
    insights = []

    # Most aggressive brand
    aggressive = (
        filtered_df.groupby("brand")["is_promotion"]
        .mean()
        .sort_values(ascending=False)
    )
    insights.append(f"• **{aggressive.index[0]}** 是目前促銷最積極的品牌（促銷天數占比 {aggressive.iloc[0]*100:.1f}%），建議密切關注其促銷節奏。")

    # Highest average price
    high_price = (
        filtered_df.groupby("brand")["promo_price"]
        .mean()
        .sort_values(ascending=False)
    )
    insights.append(f"• **{high_price.index[0]}** 平均成交價最高（約 ${high_price.iloc[0]:,.0f}），定位偏高階，適合做差異化或價值溝通。")

    # Lowest average price
    low_price = high_price.sort_values()
    insights.append(f"• **{low_price.index[0]}** 平均成交價最低（約 ${low_price.iloc[0]:,.0f}），可能採用滲透定價或高週轉策略。")

    # Promotion type
    if filtered_df["is_promotion"].sum() > 0:
        top_promo_type = (
            filtered_df[filtered_df["is_promotion"]]["promo_type"]
            .value_counts()
            .index[0]
        )
        insights.append(f"• 最常見的促銷類型是「**{top_promo_type}**」，可作為自家促銷活動設計的參考。")

    for ins in insights:
        st.markdown(ins)
else:
    st.warning("目前沒有符合篩選條件的資料，請調整左側篩選器。")

# -----------------------------
# Footer
# -----------------------------
st.markdown("---")
st.caption("""
**Final Bonus Project** | 企業管理（營銷）  
資料為模擬資料，僅供學術展示使用。  
Dashboard built with Streamlit + Plotly
""")
