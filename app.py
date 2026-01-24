import streamlit as st
import pandas as pd
from excel_processor import read_excel_file, write_grades_to_excel
from grading_agent import GradingAgent
import os
from dotenv import load_dotenv


st.set_page_config(
    page_title="PTU Student Grading System",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
        margin-top: 1rem;
    }
    .stAlert {
        margin-top: 1rem;
    }
    .upload-section {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    /* Center align images in columns */
    [data-testid="column"] img {
        display: block;
        margin-left: auto;
        margin-right: auto;
    }
    /* Hide GitHub icon and other toolbar elements */
    header[data-testid="stHeader"] {
        background-color: transparent;
    }
    /* Hide the GitHub icon */
    button[kind="header"] {
        display: none !important;
    }
    /* Hide Deploy button */
    .styles_viewerBadge__1yB5_ {
        display: none !important;
    }
    /* Hide GitHub link in menu */
    #MainMenu {
        visibility: hidden;
    }
    footer {
        visibility: hidden;
    }
    /* Keep settings menu visible */
    [data-testid="stToolbar"] {
        display: flex !important;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    # Display logos at the top
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        try:
            st.image("photo_6025872608902974669_y-removebg-preview.png", width=150)
        except:
            pass
    
    with col2:
        st.markdown('<div class="main-header">🎓 PTU Student Grading System</div>', unsafe_allow_html=True)
    
    with col3:
        try:
            st.image("photo_6025872608902974670_y-removebg-preview.png", width=150)
        except:
            pass
    
    st.markdown("---")
    
    with st.sidebar:
        st.header("📋 Instructions")
        st.markdown("""
        1. **Upload Excel File** with columns:
           - `ID`: Student ID
           - `Name`: Student name
           - `Score`: Student score
        
        2. **Enter Grading Criteria** manually
           - Example: "A: 90-100, B: 80-89, C: 70-79, D: 60-69, F: Below 60"
        
        3. **Process Grades** using AI
        
        4. **Download Results** with new Grade column
        """)
        
        st.markdown("---")
        st.info("💡 **Tip**: Configure your API key in Streamlit secrets or `.env` file")
    
    # Get API key from Streamlit secrets or environment variables
    api_key = None
    try:
        # Try Streamlit secrets first (for cloud deployment)
        api_key = st.secrets["GOOGLE_API_KEY"]
    except:
        # Fall back to environment variables (for local development)
        load_dotenv()
        api_key = os.getenv('GOOGLE_API_KEY')
    
    # Check for API key
    if not api_key:
        st.error("⚠️ GOOGLE_API_KEY not found!")
        st.markdown("""
        **For local development:** Create a `.env` file with:
        ```
        GOOGLE_API_KEY=your_api_key_here
        ```
        
        **For Streamlit Cloud:** Add your API key in the app settings under "Secrets":
        ```toml
        GOOGLE_API_KEY = "your_api_key_here"
        ```
        """)
        st.stop()
    
    # File upload section
    st.subheader("📁 Step 1: Upload Excel File")
    uploaded_file = st.file_uploader(
        "Choose an Excel file (.xlsx)",
        type=['xlsx'],
        help="File must contain ID, Name, and Score columns"
    )
    
    if uploaded_file:
        with st.spinner("Reading Excel file..."):
            df, error = read_excel_file(uploaded_file)
        
        if error:
            st.error(f"❌ {error}")
            st.stop()
        else:
            st.success(f"✅ Successfully loaded {len(df)} students")
            
            st.subheader("📊 Student Data Preview")
            st.dataframe(df, use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Students", len(df))
            with col2:
                st.metric("Average Score", f"{df['Score'].mean():.2f}")
            with col3:
                st.metric("Score Range", f"{df['Score'].min():.0f} - {df['Score'].max():.0f}")
            
            st.markdown("---")
            
            st.subheader("📝 Step 2: Enter Grading Criteria")
            
            with st.expander("💡 See Example Criteria"):
                st.code("""A+: 95-100 (Excellent)
A: 90-94 (Very Good)
B+: 85-89 (Good)
B: 80-84 (Above Average)
C+: 75-79 (Average)
C: 70-74 (Satisfactory)
D: 60-69 (Pass)
F: Below 60 (Fail)""")
            
            criteria = st.text_area(
                "Enter your grading criteria:",
                height=200,
                placeholder="Example:\nA: 90-100 (Excellent)\nB: 80-89 (Very Good)\nC: 70-79 (Good)\nD: 60-69 (Pass)\nF: Below 60 (Fail)",
                help="Define how scores map to grades. Be as detailed as possible."
            )
            
            # Add input for maximum possible score
            max_possible_score = st.number_input(
                "Maximum Possible Score (الدرجة الكلية للمادة):",
                min_value=1,
                max_value=1000,
                value=100,
                step=1,
                help="Enter the maximum possible score for this subject (e.g., 100). This is used to calculate pass/fail status (50% threshold)."
            )
            
            if criteria:
                st.markdown("---")
                
                st.subheader("🤖 Step 3: Process Grades with AI")
                
                col1, col2 = st.columns([1, 3])
                with col1:
                    process_button = st.button("🚀 Grade Students", type="primary", use_container_width=True)
                
                if process_button:
                    try:
                        with st.spinner("Initializing AI grading agent..."):
                            agent = GradingAgent(api_key=api_key)
                        
                        is_valid, msg = agent.validate_criteria(criteria)
                        if not is_valid:
                            st.warning(f"⚠️ {msg}")
                            if not st.checkbox("Proceed anyway?"):
                                st.stop()
                        
                        students_data = df.to_dict('records')
                        
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        def update_progress(current, total):
                            progress = current / total
                            progress_bar.progress(progress)
                            status_text.text(f"Grading student {current} of {total}...")
                        
                        st.info("🤖 AI is analyzing and grading students...")
                        grades = agent.batch_grade_students(
                            students_data,
                            criteria,
                            progress_callback=update_progress
                        )
                        
                        progress_bar.empty()
                        status_text.empty()
                        
                        st.session_state['graded_df'] = df.copy()
                        st.session_state['grades'] = grades
                        
                        st.success("✅ Grading completed successfully!")
                        
                    except Exception as e:
                        st.error(f"❌ Error during grading: {str(e)}")
                        st.stop()
                
                if 'graded_df' in st.session_state and 'grades' in st.session_state:
                    st.markdown("---")
                    st.subheader("📈 Grading Results")
                    
                    # Create results dataframe with Arabic column names
                    results_df = st.session_state['graded_df'].copy()
                    results_df['التقديرات'] = st.session_state['grades']
                    
                    # Add pass/fail status column (الحالة)
                    # Student passes if score >= 50% of maximum possible score
                    passing_threshold = max_possible_score * 0.5
                    results_df['الحالة'] = results_df['Score'].apply(
                        lambda score: 'ناجح' if score >= passing_threshold else 'راسب'
                    )
                    
                    st.dataframe(results_df, use_container_width=True)
                    
                    # Display pass/fail statistics
                    col1, col2, col3 = st.columns(3)
                    pass_count = (results_df['الحالة'] == 'ناجح').sum()
                    fail_count = (results_df['الحالة'] == 'راسب').sum()
                    total_students = len(results_df)
                    
                    with col1:
                        st.metric("✅ ناجح (Passed)", f"{pass_count} ({pass_count/total_students*100:.1f}%)")
                    with col2:
                        st.metric("❌ راسب (Failed)", f"{fail_count} ({fail_count/total_students*100:.1f}%)")
                    with col3:
                        st.metric("📊 Passing Threshold", f"{passing_threshold:.1f}")
                    
                    st.subheader("📊 Grade Distribution")
                    grade_counts = results_df['التقديرات'].value_counts()
                    st.bar_chart(grade_counts)
                    
                    st.markdown("---")
                    st.subheader("💾 Step 4: Download Results")
                    
                    excel_bytes = write_grades_to_excel(
                        st.session_state['graded_df'],
                        st.session_state['grades'],
                        max_possible_score
                    )
                    
                    st.download_button(
                        label="📥 Download Graded Excel File",
                        data=excel_bytes,
                        file_name="graded_students.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        type="primary",
                        use_container_width=True
                    )
                    
                    st.success("✅ Click the button above to download your graded Excel file!")
    
    # Copyright footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; padding: 20px; color: #666;'>
            <p style='margin: 0; font-size: 14px;'>© 2026 Delta Team | All Rights Reserved</p>
            <p style='margin: 5px 0 0 0; font-size: 12px;'>PTU Student Grading System</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
