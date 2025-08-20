cat > app.py << 'EOF'
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

# Configure page
st.set_page_config(
    page_title="Career Explorer 🚀",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Custom CSS for GenZ styling
def load_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    .main {
        font-family: 'Poppins', sans-serif;
    }

    .hero-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }

    .hero-title {
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }

    .hero-subtitle {
        font-size: 1.2rem;
        opacity: 0.9;
        margin-bottom: 0;
    }

    .personality-card {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%);
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
        border: none;
        color: #333;
        font-weight: 600;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }

    .personality-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%);
    }

    .career-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        border-left: 5px solid #667eea;
        transition: all 0.3s ease;
    }

    .career-card:hover {
        transform: translateX(10px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }

    .career-title {
        color: #333;
        font-size: 1.3rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    .career-preview {
        color: #666;
        font-size: 0.9rem;
        line-height: 1.4;
    }

    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }

    .job-description {
        background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 20%, #fd79a8 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        margin: 1rem 0;
    }

    .job-description h1 {
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)


# Database functions
def init_database():
    conn = sqlite3.connect('career_explorer.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS personality_types (
            id INTEGER PRIMARY KEY,
            code TEXT UNIQUE,
            name TEXT,
            description TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS careers (
            id INTEGER PRIMARY KEY,
            personality_code TEXT,
            title TEXT,
            description TEXT,
            salary_range TEXT,
            skills_needed TEXT,
            growth_outlook TEXT,
            FOREIGN KEY (personality_code) REFERENCES personality_types (code)
        )
    ''')

    personality_types = [
        ('RI', 'Realistic + Investigative', 'Practical problem solvers who love hands-on work and research'),
        ('RA', 'Realistic + Artistic', 'Creative builders who combine practical skills with artistic vision'),
        ('RS', 'Realistic + Social', 'People-focused workers who use practical skills to help others'),
        ('RE', 'Realistic + Enterprising', 'Leaders who turn practical ideas into successful ventures'),
        ('RC', 'Realistic + Conventional', 'Detail-oriented workers who excel at systematic, practical tasks'),
        ('IA', 'Investigative + Artistic', 'Creative researchers who explore ideas through innovative methods'),
        ('IS', 'Investigative + Social', 'Research-minded helpers who solve problems for people'),
        ('IE', 'Investigative + Enterprising', 'Strategic thinkers who lead through data and analysis'),
        ('IC', 'Investigative + Conventional', 'Systematic researchers who excel at detailed analysis'),
        ('AS', 'Artistic + Social', 'Creative communicators who inspire and help others'),
        ('AE', 'Artistic + Enterprising', 'Creative entrepreneurs who turn artistic vision into business success'),
        ('AC', 'Artistic + Conventional', 'Organized creatives who bring structure to artistic projects'),
        ('SE', 'Social + Enterprising', 'People-focused leaders who inspire and motivate others'),
        ('SC', 'Social + Conventional', 'Organized helpers who support others through systematic approaches'),
        ('EC', 'Enterprising + Conventional', 'Business leaders who excel at organized, strategic planning')
    ]

    for pt in personality_types:
        cursor.execute('INSERT OR REPLACE INTO personality_types (code, name, description) VALUES (?, ?, ?)', pt)

    sample_careers = [
        ('RI', 'Software Developer',
         'Design and build software applications, websites, and systems. Work with cutting-edge technologies to solve real-world problems.',
         '$70,000 - $150,000', 'Programming languages, Problem-solving, Logic, Debugging',
         'Excellent - 22% growth expected'),
        ('RI', 'Data Scientist',
         'Analyze complex data to help organizations make better decisions. Use machine learning and statistics to uncover insights.',
         '$95,000 - $170,000', 'Python/R, Statistics, Machine Learning, Data Visualization',
         'Excellent - 35% growth expected'),
        ('RI', 'Cybersecurity Analyst',
         'Protect organizations from digital threats. Monitor networks, investigate breaches, and implement security measures.',
         '$80,000 - $140,000', 'Network Security, Ethical Hacking, Risk Analysis, Incident Response',
         'Very Good - 33% growth expected'),
        ('RA', 'UX/UI Designer',
         'Create beautiful and functional digital experiences. Design apps, websites, and software interfaces that users love.',
         '$65,000 - $120,000', 'Design Software, User Research, Prototyping, Visual Design',
         'Good - 13% growth expected'),
        ('RA', 'Game Developer',
         'Bring imagination to life by creating video games. Combine technical skills with creative storytelling.',
         '$70,000 - $130,000', 'Game Engines, Programming, 3D Modeling, Storytelling', 'Good - 11% growth expected'),
        ('RA', 'Industrial Designer',
         'Design products that are both functional and beautiful. Work on everything from smartphones to furniture.',
         '$60,000 - $100,000', '3D Modeling, CAD Software, Materials Knowledge, User-Centered Design',
         'Average - 4% growth expected'),
        ('AS', 'Content Creator',
         'Create engaging content for social media, YouTube, TikTok, and other platforms. Build your personal brand while entertaining others.',
         '$30,000 - $100,000+', 'Video Editing, Social Media, Storytelling, Personal Branding',
         'Excellent - Creator economy booming'),
        ('SE', 'Marketing Manager',
         'Lead marketing campaigns and build brand awareness. Use creativity and data to reach target audiences.',
         '$65,000 - $120,000', 'Digital Marketing, Analytics, Leadership, Communication', 'Good - 10% growth expected'),
        ('IE', 'Product Manager',
         'Guide the development of products from idea to launch. Work with teams to build solutions that customers love.',
         '$90,000 - $160,000', 'Product Strategy, Data Analysis, Leadership, Communication',
         'Excellent - 19% growth expected'),
    ]

    for career in sample_careers:
        cursor.execute('''INSERT OR REPLACE INTO careers 
                         (personality_code, title, description, salary_range, skills_needed, growth_outlook) 
                         VALUES (?, ?, ?, ?, ?, ?)''', career)

    conn.commit()
    conn.close()


def get_personality_types():
    conn = sqlite3.connect('career_explorer.db')
    df = pd.read_sql_query("SELECT * FROM personality_types", conn)
    conn.close()
    return df


def get_careers_by_personality(personality_code):
    conn = sqlite3.connect('career_explorer.db')
    df = pd.read_sql_query("SELECT * FROM careers WHERE personality_code = ?", conn, params=(personality_code,))
    conn.close()
    return df


def get_career_details(career_id):
    conn = sqlite3.connect('career_explorer.db')
    df = pd.read_sql_query("SELECT * FROM careers WHERE id = ?", conn, params=(career_id,))
    conn.close()
    return df.iloc[0] if len(df) > 0 else None


# Initialize session state
def init_session_state():
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'home'
    if 'selected_personality' not in st.session_state:
        st.session_state.selected_personality = None
    if 'selected_career' not in st.session_state:
        st.session_state.selected_career = None


# Page functions
def show_home_page():
    st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">🚀 Career Explorer</h1>
        <p class="hero-subtitle">Discover your perfect career match based on your personality type! ✨</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Choose Your Personality Type Combo 🎯")
    st.markdown(
        "*Pick the combination that vibes with you the most! Each letter represents a different aspect of your personality.*")

    personality_types = get_personality_types()

    cols = st.columns(3)

    for idx, row in personality_types.iterrows():
        col_idx = idx % 3
        with cols[col_idx]:
            if st.button(
                    f"🎨 {row['code']}\n{row['name'].split(' + ')[0]} + {row['name'].split(' + ')[1]}",
                    key=f"personality_{row['code']}",
                    help=row['description']
            ):
                st.session_state.selected_personality = row['code']
                st.session_state.current_page = 'careers'
                st.experimental_rerun()

    with st.expander("🤔 What do these letters mean?"):
        st.markdown("""
        **R** - **Realistic**: Love hands-on work, practical solutions, and building things  
        **I** - **Investigative**: Enjoy research, analysis, and solving complex problems  
        **A** - **Artistic**: Thrive on creativity, self-expression, and innovative ideas  
        **S** - **Social**: Passionate about helping others and working with people  
        **E** - **Enterprising**: Natural leaders who love business and taking charge  
        **C** - **Conventional**: Excel at organization, details, and systematic work  
        """)


def show_careers_page():
    if st.button("⬅️ Back to Personality Types", key="back_to_home"):
        st.session_state.current_page = 'home'
        st.experimental_rerun()

    personality_code = st.session_state.selected_personality
    personality_types = get_personality_types()
    personality_info = personality_types[personality_types['code'] == personality_code].iloc[0]

    st.markdown(f"""
    <div class="hero-section">
        <h1 class="hero-title">💼 Careers for {personality_code}</h1>
        <p class="hero-subtitle">{personality_info['name']}</p>
        <p style="font-size: 1rem; opacity: 0.9;">{personality_info['description']}</p>
    </div>
    """, unsafe_allow_html=True)

    careers = get_careers_by_personality(personality_code)

    if len(careers) > 0:
        st.markdown("### 🌟 Perfect Career Matches for You!")

        for _, career in careers.iterrows():
            with st.container():
                st.markdown(f"""
                <div class="career-card">
                    <h3 class="career-title">{career['title']} 💫</h3>
                    <p class="career-preview">{career['description'][:150]}...</p>
                    <p><strong>💰 Salary:</strong> {career['salary_range']}</p>
                </div>
                """, unsafe_allow_html=True)

                if st.button(f"Learn More About {career['title']}", key=f"career_{career['id']}"):
                    st.session_state.selected_career = career['id']
                    st.session_state.current_page = 'career_details'
                    st.experimental_rerun()
    else:
        st.warning("🚧 We're still adding careers for this personality type! Check back soon! 🚧")
        st.markdown("In the meantime, try exploring other personality combinations! 😊")


def show_career_details_page():
    if st.button("⬅️ Back to Careers", key="back_to_careers"):
        st.session_state.current_page = 'careers'
        st.experimental_rerun()

    career = get_career_details(st.session_state.selected_career)

    if career is not None:
        st.markdown(f"""
        <div class="job-description">
            <h1>🎯 {career['title']}</h1>
            <p style="font-size: 1.2rem; margin-top: 1rem;">{career['description']}</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 💰 Salary Range")
            st.info(f"**{career['salary_range']}** per year")

            st.markdown("### 📈 Growth Outlook")
            st.success(career['growth_outlook'])

        with col2:
            st.markdown("### 🛠️ Skills You'll Need")
            skills = career['skills_needed'].split(', ')
            for skill in skills:
                st.markdown(f"• {skill}")

        st.markdown("---")
        st.markdown("### 🚀 Ready to Get Started?")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**📚 Learn More**  \nResearch online courses, degree programs, and certifications")
        with col2:
            st.markdown("**👥 Network**  \nConnect with professionals in this field on LinkedIn")
        with col3:
            st.markdown("**🎯 Practice**  \nStart building relevant skills through projects and internships")


# Main application
def main():
    load_css()
    init_database()
    init_session_state()

    if st.session_state.current_page == 'home':
        show_home_page()
    elif st.session_state.current_page == 'careers':
        show_careers_page()
    elif st.session_state.current_page == 'career_details':
        show_career_details_page()


if __name__ == "__main__":
    main()
EOF