import streamlit as st
from models.ml_model import MLModel
from datetime import datetime
import time

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="CEP - Educational Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"About": "Intelligent Educational Public Service Assistance System"}
)

# ============================================================================
# CUSTOM CSS STYLING - PROFESSIONAL DESIGN
# ============================================================================
st.markdown("""
    <style>
    /* Modern gradient background */
    body {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        min-height: 100vh;
    }
    
    /* Header styling */
    .header-container {
        text-align: center;
        color: white;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.95) 0%, rgba(118, 75, 162, 0.95) 100%);
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    }
    
    .header-title {
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    .header-subtitle {
        font-size: 1.2rem;
        margin-top: 0.5rem;
        opacity: 0.95;
    }
    
    /* Card styling */
    .card {
        background: white;
        border-radius: 12px;
        padding: 2rem;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        margin-bottom: 1.5rem;
        border-left: 5px solid #667eea;
    }
    
    .card:hover {
        box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
        transform: translateY(-2px);
    }
    
    .card-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #333;
        margin-bottom: 1rem;
    }
    
    /* Response card */
    .response-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border-radius: 12px;
        padding: 2rem;
        border-left: 5px solid #28a745;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    }
    
    .response-text {
        font-size: 1rem;
        line-height: 1.8;
        color: #333;
        white-space: pre-wrap;
    }
    
    .intent-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-weight: 600;
    }
    
    .confidence-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-weight: 600;
    }
    
    .confidence-high {
        background-color: #d4edda;
        color: #155724;
    }
    
    .disclaimer {
        background: rgba(255, 255, 255, 0.95);
        border-left: 5px solid #ffc107;
        padding: 1.5rem;
        border-radius: 8px;
    }
    
    .footer {
        text-align: center;
        color: white;
        padding: 2rem;
        margin-top: 3rem;
        border-top: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .stat-box {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    
    .stat-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #667eea;
    }
    
    .stat-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================
if "ml_model" not in st.session_state:
    st.session_state.ml_model = MLModel()

if "query_history" not in st.session_state:
    st.session_state.query_history = []

if "current_response" not in st.session_state:
    st.session_state.current_response = None

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_confidence_badge(intent):
    """Simulate confidence based on intent clarity"""
    confidence_map = {
        "admissions": 0.92,
        "exams": 0.88,
        "scholarships": 0.85,
        "policies": 0.90,
        "general": 0.75
    }
    return confidence_map.get(intent, 0.70)

def get_confidence_label(confidence):
    """Return confidence label"""
    if confidence >= 0.85:
        return "High", "confidence-high"
    elif confidence >= 0.75:
        return "Medium", "confidence-medium"
    else:
        return "Low", "confidence-low"

def get_response_for_intent(intent):
    """Generate contextual responses based on intent"""
    responses = {
        "admissions": {
            "category": "📝 Admissions & Enrollment",
            "answer": """To apply for admission, follow these steps:

1. **Eligibility Requirements:**
   • High school diploma or equivalent (GED/A-Level)
   • Minimum GPA: 3.0 on 4.0 scale
   • Standardized test scores (SAT/ACT or equivalent)
   • English proficiency (for international students)

2. **Application Process:**
   • Complete online application form
   • Submit academic transcripts
   • Write statement of purpose (250-500 words)
   • Provide 2-3 letters of recommendation
   • Pay application fee (if applicable)

3. **Key Dates:**
   • Application opens: September 1st
   • Early decision deadline: November 15th
   • Regular decision deadline: January 31st
   • Rolling admission: Applications accepted year-round

4. **Next Steps:**
   • Track your application status online
   • Attend campus visit or virtual tour
   • Contact Admissions Office for specific questions
   
**Contact:** admissions@university.edu | Phone: (555) 123-4567"""
        },
        
        "exams": {
            "category": "📚 Exams & Testing",
            "answer": """Here's everything you need to know about exams:

1. **Exam Schedule:**
   • Midterm Exams: Week 7-8 of semester
   • Final Exams: During designated exam period (2-3 weeks)
   • Check your student portal for specific dates and times
   • Makeup exams available with valid documentation

2. **Exam Preparation:**
   • Attend all lectures and review sessions
   • Use provided study guides and practice tests
   • Form study groups with classmates
   • Visit professor during office hours
   • Access tutoring center (free for students)

3. **Exam Day Guidelines:**
   • Arrive 15 minutes early
   • Bring valid student ID and required materials
   • No phones, smartwatches, or unauthorized devices
   • Ask proctor for clarification if needed

4. **Results & Grading:**
   • Results posted within 2 weeks
   • Letter grades: A (90-100), B (80-89), C (70-79), etc.
   • Grade disputes must be filed within 10 days
   • Final grades posted before semester ends

**Exam Support:** tutoring@university.edu | Testing Center: Building A, Room 101"""
        },
        
        "scholarships": {
            "category": "💰 Scholarships & Financial Aid",
            "answer": """Complete guide to scholarships and financial aid:

1. **Available Scholarships:**
   • Merit Scholarships: Based on academic achievement (up to $10,000/year)
   • Need-Based Grants: For qualifying low-income students
   • Department-Specific Scholarships: For majors like STEM, Business, Arts
   • International Student Scholarships: For qualifying international students
   • Athletic Scholarships: For talented athletes

2. **Eligibility Criteria:**
   • U.S. citizenship or permanent residency (most programs)
   • Maintain minimum 3.0 GPA
   • Full-time enrollment (12+ credits/semester)
   • Annual eligibility review required
   • No financial aid suspension

3. **Application Process:**
   • Complete FAFSA (Free Application for Federal Student Aid)
   • Visit Financial Aid Office website
   • Submit scholarship application by deadline
   • Provide proof of income and financial documents
   • Write scholarship essay (if required)

4. **Financial Aid Options:**
   • Federal Pell Grants (up to $7,395/year)
   • Subsidized Stafford Loans (6.54% interest rate)
   • Unsubsidized Stafford Loans (7.54% interest rate)
   • Parent PLUS Loans (7.54% interest rate)
   • Work-Study Program (up to $3,000/year)

5. **Important Deadlines:**
   • FAFSA deadline: June 30th (for next academic year)
   • Scholarship application deadline: March 31st
   • Appeal deadline: 30 days after financial aid award

**Financial Aid Office:** finaid@university.edu | Phone: (555) 234-5678"""
        },
        
        "policies": {
            "category": "📋 Academic Policies & Procedures",
            "answer": """Key academic policies and procedures:

1. **Attendance & Participation:**
   • Minimum attendance requirement: 80% per course
   • Unexcused absences may result in grade penalties
   • Medical documentation required for absences
   • Excused absences: doctor's note, family emergency with proof

2. **Academic Integrity:**
   • Zero tolerance policy for plagiarism
   • Use proper citation: APA, MLA, Chicago, or IEEE
   • Collaborate on group projects as assigned
   • Unauthorized collaboration = academic misconduct
   • Violations may result in failing grade or suspension

3. **Grading & GPA:**
   • GPA calculated on 4.0 scale
   • Minimum cumulative GPA: 2.0 to remain in good standing
   • Below 2.0 GPA: Academic probation for one semester
   • Grade appeals must be filed within 10 days of posting

4. **Course Policies:**
   • Course withdrawal deadline: End of Week 8
   • Withdrawal before deadline: No grade recorded (W)
   • Late withdrawal: Recorded as F
   • Late submission: 10% grade deduction per day (max 3 days)

5. **Academic Requirements:**
   • Prerequisite courses must be completed with C or higher
   • General education requirements: 40-50 credits
   • Major requirements: 40-60 credits depending on discipline
   • Electives: Remaining credits

**Registrar's Office:** registrar@university.edu | Phone: (555) 345-6789"""
        },
        
        "general": {
            "category": "ℹ️ General Information",
            "answer": """General information and student resources:

1. **Campus Services:**
   • Library: Open 8 AM - 10 PM (weekdays), 9 AM - 6 PM (weekends)
   • Student Center: Hub for student activities and events
   • Health Center: Medical services, counseling, wellness programs
   • Dining Facilities: Multiple cafeterias and food courts across campus
   • Fitness Center: Gym access included in student fees

2. **Academic Support:**
   • Tutoring Center: Free peer tutoring for all subjects
   • Writing Center: Help with essays and writing assignments
   • Math Lab: Specialized math and science tutoring
   • Online resources: Textbooks, research databases, course materials
   • Office hours: Professors available by appointment

3. **Student Life:**
   • 150+ clubs and organizations to join
   • Greek life: Fraternities and sororities
   • Sports programs: NCAA Division II athletics
   • Student government: Get involved in campus decision-making
   • Events: Concerts, workshops, networking opportunities

4. **IT & Technology:**
   • Help Desk: tech@university.edu | (555) 456-7890
   • Email: firstname.lastname@student.university.edu
   • Canvas Learning Management System for courses
   • Blackboard Collaborate for online classes
   • WiFi available across entire campus

5. **Career Services:**
   • Resume and interview preparation
   • Job search resources and internship postings
   • Alumni network connections
   • Career fairs and recruitment events
   • Salary negotiation guidance

**Contact:** info@university.edu | Main: (555) 123-4567"""
        }
    }
    
    return responses.get(intent, {
        "category": "❓ Unknown Query",
        "answer": "I wasn't able to classify your question clearly. Please try rephrasing it to be more specific about admissions, exams, scholarships, policies, or general campus information."
    })

# ============================================================================
# HEADER SECTION
# ============================================================================
st.markdown("""
    <div class="header-container">
        <h1 class="header-title">🎓 Intelligent Educational Assistant</h1>
        <p class="header-subtitle">AI-Powered Guidance for Admissions, Exams & Scholarships</p>
    </div>
""", unsafe_allow_html=True)

# ============================================================================
# MAIN CONTENT - TWO COLUMN LAYOUT
# ============================================================================
col_left, col_right = st.columns([1, 1.2], gap="large")

# ============================================================================
# LEFT COLUMN - INPUT SECTION
# ============================================================================
with col_left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    
    st.markdown('<div class="card-title">📝 Ask Your Question</div>', unsafe_allow_html=True)
    
    # Query category selector
    st.markdown('<label style="font-weight: 600;">Select Category (Optional):</label>', unsafe_allow_html=True)
    
    category_cols = st.columns(3)
    with category_cols[0]:
        cat_admissions = st.checkbox("📋 Admissions", key="cat_adm")
    with category_cols[1]:
        cat_exams = st.checkbox("📚 Exams", key="cat_exam")
    with category_cols[2]:
        cat_scholarships = st.checkbox("💰 Scholarships", key="cat_sch")
    
    category_cols2 = st.columns(2)
    with category_cols2[0]:
        cat_policies = st.checkbox("📖 Policies", key="cat_pol")
    with category_cols2[1]:
        cat_general = st.checkbox("❓ General", key="cat_gen")
    
    st.divider()
    
    # Query input
    st.markdown('<label style="font-weight: 600;">Enter Your Question:</label>', unsafe_allow_html=True)
    user_query = st.text_area(
        label="Your question",
        placeholder="Example: How do I apply for admission? What scholarships are available? When are the exams?",
        height=150,
        label_visibility="collapsed"
    )
    
    st.divider()
    
    # Submit button
    col_btn1, col_btn2 = st.columns(2)
    
    with col_btn1:
        submit_button = st.button(
            "🚀 Ask AI Assistant",
            use_container_width=True,
            type="primary"
        )
    
    with col_btn2:
        clear_button = st.button(
            "🔄 Clear",
            use_container_width=True
        )
    
    if clear_button:
        st.session_state.current_response = None
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Info box
    st.markdown("""
    <div class="disclaimer">
    <strong>💡 Pro Tips:</strong>
    <ul style="margin: 0.5rem 0; padding-left: 1.5rem;">
    <li>Be specific about your question</li>
    <li>Include relevant details (e.g., scholarship type, exam date)</li>
    <li>Use natural language - ask as you would speak</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# RIGHT COLUMN - RESPONSE SECTION
# ============================================================================
with col_right:
    if submit_button and user_query.strip():
        with st.spinner("🤔 Processing your question..."):
            time.sleep(0.3)  # Simulate processing
            
            # Get intent classification
            intent = st.session_state.ml_model.predict_intent(user_query)
            confidence = get_confidence_badge(intent)
            
            # Store response
            response_data = get_response_for_intent(intent)
            st.session_state.current_response = {
                "query": user_query,
                "intent": intent,
                "confidence": confidence,
                "response": response_data,
                "timestamp": datetime.now()
            }
            
            # Add to history
            st.session_state.query_history.append({
                "query": user_query,
                "intent": intent,
                "timestamp": datetime.now()
            })
    
    # Display response if available
    if st.session_state.current_response:
        response = st.session_state.current_response
        intent = response["intent"]
        confidence = response["confidence"]
        conf_label, conf_class = get_confidence_label(confidence)
        resp_data = response["response"]
        
        st.markdown('<div class="response-card">', unsafe_allow_html=True)
        
        # Response header
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; padding-bottom: 1rem; border-bottom: 2px solid #667eea;">
            <div>
                <span class="intent-badge">✨ {resp_data['category']}</span>
            </div>
            <div>
                <span class="confidence-badge {conf_class}">
                    🎯 Confidence: {conf_label} ({confidence:.0%})
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Response text
        st.markdown(f'<div class="response-text">{resp_data["answer"]}</div>', unsafe_allow_html=True)
        
        # Metadata
        st.divider()
        
        meta_cols = st.columns(3)
        with meta_cols[0]:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-value">{intent.upper()}</div>
                <div class="stat-label">Classification</div>
            </div>
            """, unsafe_allow_html=True)
        
        with meta_cols[1]:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-value">{confidence:.0%}</div>
                <div class="stat-label">Confidence Level</div>
            </div>
            """, unsafe_allow_html=True)
        
        with meta_cols[2]:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-value">{response['timestamp'].strftime('%H:%M')}</div>
                <div class="stat-label">Processed At</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Action buttons
        st.divider()
        button_cols = st.columns(3)
        
        with button_cols[0]:
            st.button("📋 Copy Response", use_container_width=True)
        with button_cols[1]:
            st.button("📧 Email Response", use_container_width=True)
        with button_cols[2]:
            st.button("⭐ Save as Favorite", use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    else:
        st.markdown("""
        <div class="response-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🎓</div>
            <div style="font-size: 1.3rem; font-weight: 600; color: #667eea; margin-bottom: 0.5rem;">
                Welcome to Educational Assistant
            </div>
            <div style="color: #666; font-size: 1rem;">
                Ask your question on the left to get intelligent, AI-powered guidance.
            </div>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# QUERY HISTORY SECTION (EXPANDABLE)
# ============================================================================
if st.session_state.query_history:
    with st.expander("📜 Query History", expanded=False):
        st.markdown("**Recent queries:**")
        for idx, item in enumerate(reversed(st.session_state.query_history[-5:]), 1):
            st.markdown(f"""
            **Query {idx}:** {item['query']}  
            *Classification:* **{item['intent'].upper()}** | *Time:* {item['timestamp'].strftime('%H:%M:%S')}
            """)

# ============================================================================
# FOOTER SECTION
# ============================================================================
st.markdown("""
    <div class="footer">
        <div style="margin: 0.5rem 0;">
            <strong>⚠️ Disclaimer:</strong> This system provides informational guidance only. 
            For official decisions, please contact the appropriate university department.
        </div>
        <div style="margin: 0.5rem 0;">
            © 2026 CEP - Intelligent Educational Public Service Assistance System
        </div>
        <div style="font-size: 0.85rem; opacity: 0.8; margin: 0.5rem 0;">
            Powered by Advanced Machine Learning | Built for Educational Excellence
        </div>
    </div>
""", unsafe_allow_html=True)