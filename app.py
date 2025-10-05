"""
Whitman College Course Enrollment Analytics Dashboard
Main Streamlit Application

Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pickle
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Whitman Course Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    h1 {
        color: #1f77b4;
        padding-bottom: 10px;
        border-bottom: 3px solid #1f77b4;
    }
    h2 {
        color: #2ca02c;
        margin-top: 20px;
    }
    .stAlert {
        margin-top: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# Cache data loading for performance
@st.cache_data
def load_data():
    """Load the enrollment dataset"""
    try:
        df = pd.read_csv('data/processed/enrollment_with_features.csv')
        return df
    except FileNotFoundError:
        st.error("⚠️ Data file not found. Please run the data generation and EDA notebooks first.")
        return None

@st.cache_resource
def load_model():
    """Load the trained ML model"""
    try:
        with open('src/models/best_model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('src/models/feature_columns.pkl', 'rb') as f:
            feature_columns = pickle.load(f)
        with open('src/models/model_metadata.pkl', 'rb') as f:
            metadata = pickle.load(f)
        return model, feature_columns, metadata
    except FileNotFoundError:
        st.warning("⚠️ Model not found. Please run the ML notebook first.")
        return None, None, None

# Load data
df = load_data()
model, feature_columns, model_metadata = load_model()

# Sidebar Navigation
st.sidebar.title("🎓 Navigation")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Select a Page:",
    ["📊 Overview Dashboard", "🔍 Course Explorer", "🎯 Course Predictor", "📅 Planning Assistant"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### About This Dashboard")
st.sidebar.info(
    "This dashboard analyzes course enrollment data to help students "
    "optimize their 4-year academic planning at Whitman College."
)

if model_metadata:
    st.sidebar.markdown("### Model Info")
    st.sidebar.success(f"**Model**: {model_metadata.get('model_name', 'Unknown')}")
    st.sidebar.metric("Accuracy", f"{model_metadata.get('metrics', {}).get('Accuracy', 0)*100:.1f}%")

# Main content based on selected page
if df is not None:
    
    # ============================================================
    # PAGE 1: OVERVIEW DASHBOARD
    # ============================================================
    if page == "📊 Overview Dashboard":
        st.title("📊 Course Enrollment Overview Dashboard")
        st.markdown("### Whitman College Enrollment Analytics")
        
        # Key Metrics Row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_courses = df['course_code'].nunique()
            st.metric("Total Courses", f"{total_courses:,}")
        
        with col2:
            total_offerings = len(df)
            st.metric("Total Offerings", f"{total_offerings:,}")
        
        with col3:
            avg_fill_rate = df['fill_rate'].mean()
            st.metric("Avg Fill Rate", f"{avg_fill_rate:.1f}%")
        
        with col4:
            courses_filled = df['fills_up'].sum()
            st.metric("Courses That Fill Up", f"{courses_filled:,}")
        
        st.markdown("---")
        
        # Two column layout for visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Fill Rate Distribution
            st.subheader("📈 Fill Rate Distribution")
            fig = px.histogram(
                df, 
                x='fill_rate',
                nbins=30,
                title="",
                labels={'fill_rate': 'Fill Rate (%)', 'count': 'Number of Courses'}
            )
            fig.add_vline(x=df['fill_rate'].mean(), line_dash="dash", 
                         line_color="red", annotation_text="Mean")
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Department Fill Rates
            st.subheader("🏫 Top Departments by Fill Rate")
            dept_stats = df.groupby('department').agg({
                'enrollment_cap': 'sum',
                'actual_enrollment': 'sum'
            })
            dept_stats['fill_rate'] = (dept_stats['actual_enrollment'] / 
                                       dept_stats['enrollment_cap'] * 100)
            dept_stats = dept_stats.sort_values('fill_rate', ascending=False).head(10)
            
            fig = px.bar(
                dept_stats.reset_index(),
                x='fill_rate',
                y='department',
                orientation='h',
                labels={'fill_rate': 'Fill Rate (%)', 'department': 'Department'},
                color='fill_rate',
                color_continuous_scale='RdYlGn'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Second row of visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Course Level Analysis
            st.subheader("📚 Enrollment by Course Level")
            level_stats = df.groupby('course_level')['fill_rate'].mean().sort_index()
            
            fig = px.bar(
                x=level_stats.index.astype(str),
                y=level_stats.values,
                labels={'x': 'Course Level', 'y': 'Average Fill Rate (%)'},
                color=level_stats.values,
                color_continuous_scale='Viridis'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Semester Trends
            st.subheader("🍂 Fall vs Spring Enrollment")
            semester_year = df.groupby(['year', 'semester'])['fill_rate'].mean().reset_index()
            
            fig = px.line(
                semester_year,
                x='year',
                y='fill_rate',
                color='semester',
                markers=True,
                labels={'fill_rate': 'Average Fill Rate (%)', 'year': 'Year'}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        # Key Insights
        st.markdown("---")
        st.subheader("💡 Key Insights")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info(f"**Highest Demand**: {dept_stats.index[0]} department with {dept_stats.iloc[0]['fill_rate']:.1f}% fill rate")
        
        with col2:
            fall_avg = df[df['semester'] == 'Fall']['fill_rate'].mean()
            spring_avg = df[df['semester'] == 'Spring']['fill_rate'].mean()
            diff = fall_avg - spring_avg
            st.info(f"**Seasonal Pattern**: Fall courses fill {diff:.1f}% more than Spring")
        
        with col3:
            intro_fill = df[df['course_level'] == 100]['fill_rate'].mean()
            st.info(f"**Intro Courses**: 100-level courses average {intro_fill:.1f}% fill rate")
    
    # ============================================================
    # PAGE 2: COURSE EXPLORER
    # ============================================================
    elif page == "🔍 Course Explorer":
        st.title("🔍 Course Explorer")
        st.markdown("### Search and Filter Course Offerings")
        
        # Filters in sidebar
        st.sidebar.markdown("### Filters")
        
        # Department filter
        departments = ['All'] + sorted(df['department'].unique().tolist())
        selected_dept = st.sidebar.selectbox("Department", departments)
        
        # Course level filter
        levels = ['All'] + sorted(df['course_level'].unique().tolist())
        selected_level = st.sidebar.selectbox("Course Level", levels)
        
        # Semester filter
        semesters = ['All'] + sorted(df['semester'].unique().tolist())
        selected_semester = st.sidebar.selectbox("Semester", semesters)
        
        # Year filter
        years = ['All'] + sorted(df['year'].unique().tolist(), reverse=True)
        selected_year = st.sidebar.selectbox("Year", years)
        
        # Fill rate filter
        min_fill_rate = st.sidebar.slider("Minimum Fill Rate (%)", 0, 100, 0)
        
        # Apply filters
        filtered_df = df.copy()
        
        if selected_dept != 'All':
            filtered_df = filtered_df[filtered_df['department'] == selected_dept]
        
        if selected_level != 'All':
            filtered_df = filtered_df[filtered_df['course_level'] == selected_level]
        
        if selected_semester != 'All':
            filtered_df = filtered_df[filtered_df['semester'] == selected_semester]
        
        if selected_year != 'All':
            filtered_df = filtered_df[filtered_df['year'] == selected_year]
        
        filtered_df = filtered_df[filtered_df['fill_rate'] >= min_fill_rate]
        
        # Search box
        search_term = st.text_input("🔎 Search by course code or name:", "")
        if search_term:
            filtered_df = filtered_df[
                filtered_df['course_code'].str.contains(search_term, case=False, na=False) |
                filtered_df['course_name'].str.contains(search_term, case=False, na=False)
            ]
        
        # Display results
        st.markdown(f"### Found {len(filtered_df)} courses")
        
        if len(filtered_df) > 0:
            # Sort options
            sort_by = st.selectbox(
                "Sort by:",
                ['Fill Rate (High to Low)', 'Fill Rate (Low to High)', 
                 'Course Code', 'Enrollment Cap']
            )
            
            if sort_by == 'Fill Rate (High to Low)':
                filtered_df = filtered_df.sort_values('fill_rate', ascending=False)
            elif sort_by == 'Fill Rate (Low to High)':
                filtered_df = filtered_df.sort_values('fill_rate', ascending=True)
            elif sort_by == 'Course Code':
                filtered_df = filtered_df.sort_values('course_code')
            elif sort_by == 'Enrollment Cap':
                filtered_df = filtered_df.sort_values('enrollment_cap', ascending=False)
            
            # Display table
            display_df = filtered_df[[
                'course_code', 'course_name', 'department', 'course_level',
                'semester', 'year', 'enrollment_cap', 'actual_enrollment', 
                'fill_rate', 'prerequisites'
            ]].copy()
            
            display_df['fill_rate'] = display_df['fill_rate'].round(1)
            display_df.columns = [
                'Code', 'Name', 'Department', 'Level', 'Semester', 'Year',
                'Cap', 'Enrolled', 'Fill Rate (%)', 'Prerequisites'
            ]
            
            # Add color coding to fill rate
            def color_fill_rate(val):
                if val >= 90:
                    return 'background-color: #d4edda'
                elif val >= 70:
                    return 'background-color: #fff3cd'
                else:
                    return 'background-color: #f8d7da'
            
            styled_df = display_df.style.applymap(
                color_fill_rate, 
                subset=['Fill Rate (%)']
            )
            
            st.dataframe(styled_df, use_container_width=True, height=600)
            
            # Download button
            csv = display_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Results as CSV",
                data=csv,
                file_name="course_search_results.csv",
                mime="text/csv"
            )
        else:
            st.warning("No courses found matching your criteria. Try adjusting the filters.")
    
    # ============================================================
    # PAGE 3: COURSE PREDICTOR
    # ============================================================
    elif page == "🎯 Course Predictor":
        st.title("🎯 Course Fill-Up Predictor")
        st.markdown("### Will this course fill up? Let AI predict!")
        
        if model is None:
            st.error("⚠️ Model not loaded. Please run the ML notebook first.")
        else:
            st.info("💡 **How it works**: Based on historical data, our ML model predicts whether a course will fill to ≥90% capacity.")
            
            # Input form
            st.markdown("### Enter Course Details:")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                input_dept = st.selectbox("Department", sorted(df['department'].unique()))
                input_level = st.selectbox("Course Level", [100, 200, 300, 400])
                input_has_prereq = st.checkbox("Has Prerequisites")
            
            with col2:
                input_semester = st.selectbox("Semester", ['Fall', 'Spring'])
                input_year = st.number_input("Year", min_value=2024, max_value=2030, value=2025)
                input_cap = st.number_input("Enrollment Cap", min_value=5, max_value=100, value=25)
            
            with col3:
                # Historical fill rate (use department average if unknown)
                dept_avg = df[df['department'] == input_dept]['fill_rate'].mean()
                input_hist_fill = st.slider(
                    "Historical Fill Rate (%)", 
                    min_value=0.0, 
                    max_value=100.0, 
                    value=float(dept_avg),
                    help="Average fill rate of similar courses. Default is department average."
                )
            
            # Predict button
            if st.button("🔮 Predict Enrollment", type="primary"):
                # Prepare input features
                input_data = {
                    'has_prerequisites': int(input_has_prereq),
                    'is_intro': int(input_level == 100),
                    'is_intermediate': int(input_level == 200),
                    'is_advanced': int(input_level == 300),
                    'is_seminar': int(input_level == 400),
                    'cap_normalized': (input_cap - df['enrollment_cap'].mean()) / df['enrollment_cap'].std(),
                    'is_fall': int(input_semester == 'Fall'),
                    'year': input_year,
                    'historical_fill_rate': input_hist_fill,
                }
                
                # Add department dummies
                for col in feature_columns:
                    if col.startswith('dept_'):
                        dept_name = col.replace('dept_', '')
                        input_data[col] = int(dept_name == input_dept)
                
                # Create DataFrame with correct column order
                input_df = pd.DataFrame([input_data])[feature_columns]
                
                # Make prediction
                prediction = model.predict(input_df)[0]
                probability = model.predict_proba(input_df)[0][1]
                
                # Display results
                st.markdown("---")
                st.markdown("### 🎯 Prediction Results")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if prediction == 1:
                        st.success("### ✅ WILL FILL UP")
                        st.markdown("**Recommendation**: Register early!")
                    else:
                        st.info("### ℹ️ UNLIKELY TO FILL")
                        st.markdown("**Recommendation**: Standard registration timing should work.")
                
                with col2:
                    st.metric("Confidence", f"{probability*100:.1f}%")
                    st.progress(probability)
                
                with col3:
                    estimated_enrollment = int(input_cap * (probability if prediction == 1 else probability * 0.8))
                    st.metric("Estimated Enrollment", f"{estimated_enrollment}/{input_cap}")
                
                # Additional insights
                st.markdown("---")
                st.markdown("### 📊 Comparative Analysis")
                
                # Compare to similar courses
                similar_courses = df[
                    (df['department'] == input_dept) & 
                    (df['course_level'] == input_level)
                ]
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Similar Courses in this Department:**")
                    st.metric("Average Fill Rate", f"{similar_courses['fill_rate'].mean():.1f}%")
                    st.metric("Courses that Fill Up", f"{similar_courses['fills_up'].sum()} / {len(similar_courses)}")
                
                with col2:
                    st.markdown("**Historical Trends:**")
                    fig = px.box(
                        similar_courses,
                        y='fill_rate',
                        title=f"{input_dept} {input_level}-level Fill Rates"
                    )
                    fig.add_hline(y=probability*100, line_dash="dash", 
                                 line_color="red", annotation_text="Predicted")
                    st.plotly_chart(fig, use_container_width=True)
    
    # ============================================================
    # PAGE 4: PLANNING ASSISTANT
    # ============================================================
    elif page == "📅 Planning Assistant":
        st.title("📅 4-Year Course Planning Assistant")
        st.markdown("### Plan your academic journey strategically")
        
        # Major selection
        st.markdown("### Step 1: Select Your Major")
        
        # Get departments for major options
        majors = sorted(df['department'].unique())
        selected_major = st.selectbox("Major:", majors)
        
        # Show major requirements (simulated)
        st.markdown(f"### {selected_major} Major Overview")
        
        major_courses = df[df['department'] == selected_major].copy()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_courses = major_courses['course_code'].nunique()
            st.metric("Total Courses Offered", total_courses)
        
        with col2:
            avg_fill = major_courses['fill_rate'].mean()
            st.metric("Avg Department Fill Rate", f"{avg_fill:.1f}%")
        
        with col3:
            competitive = major_courses[major_courses['fills_up'] == 1]['course_code'].nunique()
            st.metric("High-Demand Courses", competitive)
        
        # Course recommendations by year
        st.markdown("---")
        st.markdown("### Step 2: Recommended Course Sequence")
        
        tab1, tab2, tab3, tab4 = st.tabs(["First Year", "Sophomore", "Junior", "Senior"])
        
        with tab1:
            st.markdown("#### 🎓 First Year Courses (100-level)")
            first_year = major_courses[major_courses['course_level'] == 100].groupby('course_code').agg({
                'course_name': 'first',
                'fill_rate': 'mean',
                'fills_up': 'mean',
                'prerequisites': 'first'
            }).reset_index()
            first_year['priority'] = first_year['fills_up'].apply(
                lambda x: '🔴 HIGH' if x >= 0.7 else '🟡 MEDIUM' if x >= 0.4 else '🟢 LOW'
            )
            first_year = first_year.sort_values('fills_up', ascending=False)
            
            st.dataframe(
                first_year[['course_code', 'course_name', 'fill_rate', 'priority']].rename(columns={
                    'course_code': 'Code',
                    'course_name': 'Name',
                    'fill_rate': 'Avg Fill Rate (%)',
                    'priority': 'Registration Priority'
                }),
                use_container_width=True
            )
        
        with tab2:
            st.markdown("#### 📚 Sophomore Year (200-level)")
            sophomore = major_courses[major_courses['course_level'] == 200].groupby('course_code').agg({
                'course_name': 'first',
                'fill_rate': 'mean',
                'fills_up': 'mean',
                'prerequisites': 'first'
            }).reset_index()
            sophomore['priority'] = sophomore['fills_up'].apply(
                lambda x: '🔴 HIGH' if x >= 0.7 else '🟡 MEDIUM' if x >= 0.4 else '🟢 LOW'
            )
            sophomore = sophomore.sort_values('fills_up', ascending=False)
            
            st.dataframe(
                sophomore[['course_code', 'course_name', 'fill_rate', 'priority', 'prerequisites']].rename(columns={
                    'course_code': 'Code',
                    'course_name': 'Name',
                    'fill_rate': 'Avg Fill Rate (%)',
                    'priority': 'Registration Priority',
                    'prerequisites': 'Prerequisites'
                }),
                use_container_width=True
            )
        
        with tab3:
            st.markdown("#### 🎯 Junior Year (300-level)")
            junior = major_courses[major_courses['course_level'] == 300].groupby('course_code').agg({
                'course_name': 'first',
                'fill_rate': 'mean',
                'fills_up': 'mean',
                'prerequisites': 'first'
            }).reset_index()
            junior['priority'] = junior['fills_up'].apply(
                lambda x: '🔴 HIGH' if x >= 0.7 else '🟡 MEDIUM' if x >= 0.4 else '🟢 LOW'
            )
            junior = junior.sort_values('fills_up', ascending=False)
            
            st.dataframe(
                junior[['course_code', 'course_name', 'fill_rate', 'priority', 'prerequisites']].rename(columns={
                    'course_code': 'Code',
                    'course_name': 'Name',
                    'fill_rate': 'Avg Fill Rate (%)',
                    'priority': 'Registration Priority',
                    'prerequisites': 'Prerequisites'
                }),
                use_container_width=True
            )
        
        with tab4:
            st.markdown("#### 🎓 Senior Year (400-level)")
            senior = major_courses[major_courses['course_level'] == 400].groupby('course_code').agg({
                'course_name': 'first',
                'fill_rate': 'mean',
                'fills_up': 'mean',
                'prerequisites': 'first'
            }).reset_index()
            senior['priority'] = senior['fills_up'].apply(
                lambda x: '🔴 HIGH' if x >= 0.7 else '🟡 MEDIUM' if x >= 0.4 else '🟢 LOW'
            )
            senior = senior.sort_values('fills_up', ascending=False)
            
            st.dataframe(
                senior[['course_code', 'course_name', 'fill_rate', 'priority', 'prerequisites']].rename(columns={
                    'course_code': 'Code',
                    'course_name': 'Name',
                    'fill_rate': 'Avg Fill Rate (%)',
                    'priority': 'Registration Priority',
                    'prerequisites': 'Prerequisites'
                }),
                use_container_width=True
            )
        
        # Key recommendations
        st.markdown("---")
        st.markdown("### 💡 Strategic Planning Tips")
        
        high_demand = major_courses[major_courses['fills_up'] == 1].groupby('course_code').size().index.tolist()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success("**Priority Registration Recommendations:**")
            st.markdown(f"- **{len(high_demand)} courses** in {selected_major} consistently fill up")
            st.markdown("- Register for high-demand courses during your earliest registration window")
            st.markdown("- Complete prerequisites early to avoid scheduling conflicts")
            st.markdown("- Consider taking popular courses in off-peak semesters")
        
        with col2:
            st.info("**Enrollment Patterns:**")
            fall_vs_spring = major_courses.groupby('semester')['fill_rate'].mean()
            if 'Fall' in fall_vs_spring.index and 'Spring' in fall_vs_spring.index:
                if fall_vs_spring['Fall'] > fall_vs_spring['Spring']:
                    st.markdown(f"- Fall courses fill {fall_vs_spring['Fall'] - fall_vs_spring['Spring']:.1f}% more")
                    st.markdown("- Consider taking requirements in Spring for better availability")
                else:
                    st.markdown("- Spring and Fall have similar enrollment patterns")
            st.markdown(f"- Average wait time for popular courses: Based on {avg_fill:.0f}% fill rate")

else:
    st.error("⚠️ Unable to load data. Please check that you've run the data generation scripts.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>Built with ❤️ using Streamlit | Data Science Portfolio Project</p>
        <p><small>Course Enrollment Analytics Dashboard v1.0</small></p>
    </div>
    """,
    unsafe_allow_html=True
)