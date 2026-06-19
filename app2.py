import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os

# --- PAGE SETUP ---
st.set_page_config(
    page_title="EduPro Analytics Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PREMIUM DATA ANALYTICS DARK-MODE SKIN & LAYOUT CSS ---
st.markdown("""
    <style>
    /* Completely removes the default Streamlit top header bar gap */
    [data-testid="stHeader"] {
        background-color: rgba(0,0,0,0) !important;
        height: 0rem !important;
    }
    
    /* Main body background color transformation and layout spacing overrides */
    .stApp {
        background-color: #111723;
        color: #F8F9FA;
    }
    
    /* Forces the main layout container to sit perfectly flush at the top */
    .block-container {
        padding-top: 0.5rem !important; 
        padding-bottom: 1rem;
    }
    
    /* Elegant Sidebar background modification */
    section[data-testid="stSidebar"] {
        background-color: #1F293D !important;
        border-right: 1px solid #374151;
    }
    section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] p {
        color: #F8F9FA !important;
    }
    
    /* KPI Metric styling blocks */
    .kpi-box {
        background-color: #1F293D;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0px 4px 15px rgba(0, 0, 0, 0.25);
        text-align: center;
        border-left: 5px solid #3B82F6;
        border: 1px solid #374151;
    }
    .kpi-box h5 {
        color: #9CA3AF !important;
        margin-bottom: 8px;
        font-size: 1rem;
    }
    .kpi-box h2 {
        color: #FFFFFF !important;
        font-weight: 700;
        margin: 0;
    }
    
    /* Signature Box Styling inside Filters Panel */
    .watermark-box {
        background-color: #2D3748;
        border-radius: 8px;
        padding: 12px;
        text-align: center;
        font-weight: 600;
        color: #60A5FA;
        margin-top: 25px;
        border: 1px dashed #3B82F6;
        letter-spacing: 0.5px;
    }
    
    /* Global Plotly text modifications back up overrides */
    h1, h2, h3, h4, .stMarkdown {
        color: #FFFFFF;
    }
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR & UNIFIED MENTOR LOGO INTEGRATION ---
with st.sidebar:
    un_logo_path = "UNlogo.png"
    if os.path.exists(un_logo_path):
        st.image(un_logo_path, use_container_width=True)
    else:
        st.info("💡 Place 'UNlogo.png' in your project folder to display the Mentor logo.")
        
    st.markdown("## **Global Navigation**")
    st.markdown("---")
    
    # Dashboard Page Router
    page = st.radio(
        "Select Analytical View:",
        ["Executive Profile & KPI Overview", "Experience vs. Performance", "Course Quality & Impact Insights"]
    )

# --- DATA LOADING & DATA RELATIONSHIP INTEGRATION ---
@st.cache_data
def load_and_clean_data():
    excel_file = "EduPro Online Platform.xlsx"
    
    if not os.path.exists(excel_file):
        raise FileNotFoundError(f"Could not find the master file '{excel_file}' in your directory.")
    
    teachers = pd.read_excel(excel_file, sheet_name="Teachers")
    courses = pd.read_excel(excel_file, sheet_name="Courses")
    transactions = pd.read_excel(excel_file, sheet_name="Transactions")
    
    # Strip whitespace formatting anomalies from rows
    for df_item in [teachers, courses, transactions]:
        for col in df_item.select_dtypes(include='object').columns:
            df_item[col] = df_item[col].astype(str).str.strip()
            
    # Core Join Mechanics linking transaction paths
    df_merged = transactions.merge(courses, on="CourseID", how="inner")
    df_merged = df_merged.merge(teachers, on="TeacherID", how="inner")
    
    # Derived performance grouping features
    def assign_performance_tier(rating):
        if rating >= 4.5: return "High-Rated"
        elif rating >= 3.5: return "Mid-Rated"
        else: return "Low-Rated"
        
    def assign_experience_tier(exp):
        if exp <= 2: return "0-2 Years(Junior)"
        elif exp <= 5: return "3-5 Years(Mid)"
        else: return "6+ Years(Senior)"
        
    df_merged["Teacher Rating Tier"] = df_merged["TeacherRating"].apply(assign_performance_tier)
    df_merged["Experience Tier"] = df_merged["YearsOfExperience"].apply(assign_experience_tier)
    
    return df_merged, teachers, courses

try:
    df, df_teachers, df_courses = load_and_clean_data()
except Exception as e:
    st.error(f"Initialization Error: {e}")
    st.stop()

# --- SIDEBAR INTERACTIVE FILTERS & WATERMARK ---
with st.sidebar:
    st.markdown("---")
    st.markdown("### **Data Granularity Slicers**")
    
    all_expertise = sorted(df["Expertise"].dropna().unique())
    selected_expertise = st.multiselect("Instructor Expertise Area:", options=all_expertise, default=all_expertise)
    
    all_categories = sorted(df["CourseCategory"].dropna().unique())
    selected_categories = st.multiselect("Course Subject Category:", options=all_categories, default=all_categories)
    
    all_levels = sorted(df["CourseLevel"].dropna().unique())
    selected_levels = st.multiselect("Target Learning Level:", options=all_levels, default=all_levels)
    
    min_r, max_r = float(df["TeacherRating"].min()), float(df["TeacherRating"].max())
    selected_rating_range = st.slider("Instructor Rating Filter Spread:", min_r, max_r, (min_r, max_r))
    
    # Swathi's Verification Signature Box inside Filters Panel
    st.markdown("<div class='watermark-box'>✍️ Created by Swathi.A</div>", unsafe_allow_html=True)

# Apply runtime data slicing calculations
df_filtered = df[
    (df["Expertise"].isin(selected_expertise)) &
    (df["CourseCategory"].isin(selected_categories)) &
    (df["CourseLevel"].isin(selected_levels)) &
    (df["TeacherRating"].between(selected_rating_range[0], selected_rating_range[1]))
]

# --- DESIGN CHART PLOTLY CUSTOM SYSTEM FOR DARK BACKGROUNDS ---
def design_dark_layout(fig):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#F8F9FA',
        xaxis=dict(gridcolor='#2D3748', zerolinecolor='#2D3748'),
        yaxis=dict(gridcolor='#2D3748', zerolinecolor='#2D3748'),
        margin=dict(t=30, b=30, l=20, r=20)
    )
    return fig

# ----------------------------------------------------
# PAGE 1: EXECUTIVE PROFILE & KPI OVERVIEW
# ----------------------------------------------------
if page == "Executive Profile & KPI Overview":
    # 🌟 CORE STRUCTURAL TOP HEADER BANNER (Edu Pro Logo & Full Title Header)
    title_col_left, title_col_right = st.columns([1, 4])
    
    with title_col_left:
        edu_logo_path = "Edu Pro logo.png"
        if os.path.exists(edu_logo_path):
            st.image(edu_logo_path, width=160)
        else:
            st.warning("⚠️ Logo Missing")
            
    with title_col_right:
        st.markdown("<h1 style='margin-bottom: 0px; padding-top: 10px;'>Instructor Performance and Course Quality Evaluation on EduPro</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color: #9CA3AF; font-size: 1.1rem; margin-top: 5px;'>Corporate Strategic Performance Portal & Business Insights Matrix</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # -------------------------------------------------------------------------
    # 🟢 CORRECTION FIX: DEDUPLICATING ENTITIES TO MATCH POWER BI EXACTLY
    # -------------------------------------------------------------------------
    
    # 1. Total absolute transactional volume remains row-based
    total_enrollments = len(df_filtered)
    
    # 2. Average Course Rating: Group by unique CourseID first to remove transaction row weight
    unique_courses_snapshot = df_filtered.drop_duplicates(subset=["CourseID"])
    avg_course_rating = unique_courses_snapshot["CourseRating"].mean()
    
    # 3. Average Teacher Rating: Group by unique TeacherID first to remove transaction row weight
    unique_teachers_snapshot = df_filtered.drop_duplicates(subset=["TeacherID"])
    avg_teacher_rating = unique_teachers_snapshot["TeacherRating"].mean()
    
    # 4. Consistency Index based on unique course structural distribution variance
    r_consistency = unique_courses_snapshot["CourseRating"].std() if len(unique_courses_snapshot) > 1 else 0
    r_consistency_label = f"{r_consistency:.2f} (Stable)" if r_consistency < 0.5 else f"{r_consistency:.2f} (Volatile)"
    
    # 5. Experience Impact Score calculated against true average faculty tenure
    avg_exp = unique_teachers_snapshot["YearsOfExperience"].mean()
    exp_impact = (avg_course_rating / avg_exp) if avg_exp > 0 else 0
    # -------------------------------------------------------------------------
    # Display Operational KPIs
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.markdown(f"<div class='kpi-box'><h5>Total Enrollments</h5><h2>{total_enrollments:,}</h2></div>", unsafe_allow_html=True)
    with kpi2:
        st.markdown(f"<div class='kpi-box'><h5>Avg Course Rating</h5><h2>{avg_course_rating:.2f} ⭐</h2></div>", unsafe_allow_html=True)
    with kpi3:
        st.markdown(f"<div class='kpi-box'><h5>Avg Teacher Rating</h5><h2>{avg_teacher_rating:.2f} ⭐</h2></div>", unsafe_allow_html=True)
    with kpi4:
        st.markdown(f"<div class='kpi-box'><h5>Consistency Index</h5><h2>{r_consistency_label}</h2></div>", unsafe_allow_html=True)
    with kpi5:
        st.markdown(f"<div class='kpi-box'><h5>Exp Impact Score</h5><h2>{exp_impact:.2f}</h2></div>", unsafe_allow_html=True)
        
    st.markdown("---")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Faculty Age Structural Bracket")
        fig_age = px.histogram(df_filtered.drop_duplicates(subset=["TeacherID"]), x="Age", nbins=6, 
                               labels={'Age': 'Instructor Age', 'count': 'Headcount'}, color_discrete_sequence=['#3B82F6'])
        st.plotly_chart(design_dark_layout(fig_age), use_container_width=True)
        
    with c2:
        st.subheader("Platform Quality Spread Distribution")
        fig_rate = px.histogram(df_filtered.drop_duplicates(subset=["TeacherID"]), x="TeacherRating", nbins=8,
                                labels={'TeacherRating': 'Teacher Rating Base'}, color_discrete_sequence=['#10B981'])
        st.plotly_chart(design_dark_layout(fig_rate), use_container_width=True)
        
    with c3:
        st.subheader("Tenure Experience Group Spread")
        fig_exp = px.histogram(df_filtered.drop_duplicates(subset=["TeacherID"]), x="YearsOfExperience", nbins=6,
                               labels={'YearsOfExperience': 'Years of Dedicated Experience'}, color_discrete_sequence=['#06B6D4'])
        st.plotly_chart(design_dark_layout(fig_exp), use_container_width=True)
        
    st.markdown("---")
    st.subheader("🏆 Live Faculty Strategic Performance Leaderboard")
    
    leaderboard = df_filtered.groupby("TeacherName").agg(
        Expertise=("Expertise", "first"),
        Tenure_Years=("YearsOfExperience", "first"),
        Avg_Teacher_Rating=("TeacherRating", "first"),
        Total_Student_Volume=("TransactionID", "count")
    ).reset_index().sort_values(by="Avg_Teacher_Rating", ascending=False)
    
    st.dataframe(leaderboard.rename(columns={
        "TeacherName": "Instructor Name",
        "Tenure_Years": "Experience (Years)",
        "Avg_Teacher_Rating": "Instructor Rating Metric",
        "Total_Student_Volume": "Total Enrollments Managed"
    }), use_container_width=True, hide_index=True)

# ----------------------------------------------------
# PAGE 2: EXPERIENCE VS. PERFORMANCE
# ----------------------------------------------------
elif page == "Experience vs. Performance":
    st.title("📉 Experience vs. Performance Analytics Framework")
    st.markdown("Evaluating tenure returns and verifying variation models across individual metrics.")
    st.markdown("---")
    
    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("Correlation: Years Of Experience vs. Teacher Rating")
        scatter_data = df_filtered.groupby("TeacherName").agg(
            YearsOfExperience=("YearsOfExperience", "first"),
            TeacherRating=("TeacherRating", "first")
        ).reset_index()
        
        fig_scatter = px.scatter(scatter_data, x="YearsOfExperience", y="TeacherRating",
                                 hover_name="TeacherName", trendline="ols",
                                 labels={'YearsOfExperience': 'Years of Experience', 'TeacherRating': 'Teacher Quality Rating'},
                                 color_discrete_sequence=['#3B82F6'])
        st.plotly_chart(design_dark_layout(fig_scatter), use_container_width=True)
        
    with col_right:
        st.subheader("Course Quality Trajectory by Tenure Year")
        line_data = df_filtered.groupby("YearsOfExperience")["CourseRating"].mean().reset_index()
        fig_line = px.line(line_data, x="YearsOfExperience", y="CourseRating", markers=True,
                           labels={'YearsOfExperience': 'Exact Years of Experience', 'CourseRating': 'Average Course Rating Output'},
                           color_discrete_sequence=['#F59E0B'])
        st.plotly_chart(design_dark_layout(fig_line), use_container_width=True)

# ----------------------------------------------------
# PAGE 3: COURSE QUALITY & IMPACT INSIGHTS
# ----------------------------------------------------
elif page == "Course Quality & Impact Insights":
    st.title("🎛️ Course Quality Evaluation & Structural Impact Analysis")
    st.markdown("---")
    
    grid1_l, grid1_r = st.columns([3, 2])
    with grid1_l:
        st.subheader("Course Quality Matrix Heatmap (Category vs. Difficulty)")
        heatmap_data = df_filtered.pivot_table(index="CourseCategory", columns="CourseLevel", values="CourseRating", aggfunc="mean")
        fig_heat = px.imshow(heatmap_data, text_auto=".2f", color_continuous_scale="RdYlGn",
                             labels=dict(x="Difficulty Tier Level", y="Course Domain Category", color="Avg Rating"))
        st.plotly_chart(design_dark_layout(fig_heat), use_container_width=True)
        
    with grid1_r:
        st.subheader("Gender Demographics Distribution Across Course Tiers")
        fig_gender = px.histogram(df_filtered, y="CourseLevel", color="Gender", barmode="stack",
                                  barnorm="percent", orientation="h",
                                  labels={'percent': 'Percentage Allocation Split', 'CourseLevel': 'Difficulty Level'},
                                  color_discrete_map={'Female': '#3B82F6', 'Male': '#1D4ED8'})
        st.plotly_chart(design_dark_layout(fig_gender), use_container_width=True)
        
    st.markdown("---")
    st.subheader("⚡ Instructor Impact Evaluation Tree & Influence Volumes")
    grid2_l, grid2_r = st.columns([4, 5])
    
    with grid2_l:
        st.markdown("#### Operational Breakdown Tree Hierarchy (Network Flow Map)")
        tree_src = df_filtered.groupby(["CourseCategory", "Experience Tier"]).size().reset_index(name="Count")
        
        unique_nodes = list(pd.concat([tree_src["CourseCategory"], tree_src["Experience Tier"]]).unique())
        node_map = {node: i for i, node in enumerate(unique_nodes)}
        
        fig_tree = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15, thickness=20, line=dict(color="black", width=0.5),
                label=unique_nodes, color="#3B82F6"
            ),
            link=dict(
                source=tree_src["CourseCategory"].map(node_map),
                target=tree_src["Experience Tier"].map(node_map),
                value=tree_src["Count"],
                color="rgba(59, 130, 246, 0.2)"
            )
        )])
        fig_tree.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', font_color='#F8F9FA',
            margin=dict(t=10, b=10, l=10, r=10), height=380
        )
        st.plotly_chart(fig_tree, use_container_width=True)
        
    with grid2_r:
        st.markdown("#### Enrollment Volume Influenced by Instructor Quality Tier")
        
        total_unfiltered_enrollments = len(df)
        tier_summary = df_filtered.groupby("Teacher Rating Tier").agg(
            Volume=("TransactionID", "count"),
            AvgCourseRating=("CourseRating", "mean")
        ).reset_index()
        
        tier_summary["Enrollment Influence Ratio (%)"] = (tier_summary["Volume"] / total_unfiltered_enrollments) * 100
        
        fig_dual = go.Figure()
        fig_dual.add_trace(go.Bar(
            x=tier_summary["Teacher Rating Tier"], y=tier_summary["Volume"],
            name="Total Enrollments", marker_color="#3B82F6",
            text=tier_summary["Volume"], textposition='auto'
        ))
        fig_dual.add_trace(go.Scatter(
            x=tier_summary["Teacher Rating Tier"], y=tier_summary["AvgCourseRating"],
            name="Avg Course Rating Output", yaxis="y2",
            mode="lines+markers", marker=dict(size=10), line=dict(color="#60A5FA", width=3)
        ))
        
        fig_dual.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="left", x=0.01),
            yaxis=dict(title="Total Absolute Enrollments Volume"),
            yaxis2=dict(title="Average Content Course Rating", overlaying="y", side="right", range=[1, 5])
        )
        st.plotly_chart(design_dark_layout(fig_dual), use_container_width=True)

# --- FOOTER BANNER ---
st.markdown("---")
st.markdown("<p style='text-align: center; color: #6B7280;'>EduPro Analytics Core Portal | Developed for Unified Mentor Internship Framework © 2026</p>", unsafe_allow_html=True)