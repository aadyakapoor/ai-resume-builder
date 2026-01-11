import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.colors import navy
from io import BytesIO
import google.generativeai as genai
import re


st.set_page_config(page_title="AI Resume Builder", page_icon="📄", layout="wide")


api_key='AIzaSyDLw0FbZoEXlUDsZu-OA2y_hYqtSQuGpnk'
if not api_key:
    st.error("⚠️ Gemini API key not found!")
    st.stop()
genai.configure(api_key=api_key)


def clean_ai_content(text):
    """Clean AI-generated content of unwanted formatting and templates"""
    if not text: return ""
    
    
    text = re.sub(r'[*#`]', '', text)
    
    
    text = re.sub(r'\[.*?\]', '', text)  
    text = re.sub(r'\(.*?\)', '', text)  
    
    
    template_phrases = [
        r'Remember to.*?\.', r'Note:.*?\.', r'This is a template.*?\.',
        r'Replace.*?\.', r'Tailor.*?\.', r'Consider.*?\.',
        r'\*\*.*?\*\*:', r'##.*?##', r'Professional Summary',
        r'Skills', r'Experience', r'Education', r'Projects'
    ]
    
    for phrase in template_phrases:
        text = re.sub(phrase, '', text, flags=re.IGNORECASE | re.DOTALL)
    
    
    text = re.sub(r'\n\s*\n', '\n', text)  
    text = re.sub(r'^\s+|\s+$', '', text, flags=re.MULTILINE)  
    
    
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if line and not re.match(r'^[•\-\*]\s*$', line):  
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines).strip()

def format_bullets(text, style):
    """Convert multi-line text into bullet points"""
    if not text: return None
    
    
    text = clean_ai_content(text)
    if not text: return None
    
    
    text = re.sub(r'^[•\-\*]\s*', '', text, flags=re.MULTILINE)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    
    valid_lines = []
    for line in lines:
        if len(line) > 10 and not re.search(r'\[|\]|\(.*\)', line):
            valid_lines.append(line)
    
    if not valid_lines:
        return None
        
    items = [ListItem(Paragraph(line, style)) for line in valid_lines]
    return ListFlowable(items, bulletType='bullet')

def generate_ai_content(prompt):
    """Generate content using Gemini AI with better prompting"""
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        resp = model.generate_content(prompt)
        return clean_ai_content(resp.text) if resp.text else ""
    except Exception as e:
        st.error(f"AI generation error: {str(e)}")
        return ""

def create_resume_pdf(user_data, ai_content):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                            rightMargin=50, leftMargin=50,
                            topMargin=50, bottomMargin=50)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=22, alignment=TA_CENTER, textColor=navy, spaceAfter=10)
    header_style = ParagraphStyle('Header', parent=styles['Heading2'], fontSize=14, alignment=TA_LEFT, textColor=navy, spaceBefore=12, spaceAfter=6)
    normal_style = ParagraphStyle('Normal', parent=styles['Normal'], fontSize=11, spaceAfter=6)
    contact_style = ParagraphStyle('Contact', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER, spaceAfter=12)

    story = []

    
    contact_info = f"{user_data['email']} | {user_data['phone']}"
    if user_data.get('linkedin'):
        contact_info += f" | {user_data['linkedin']}"
    if user_data.get('github'):
        contact_info += f" | {user_data['github']}"

    story.append(Paragraph(user_data['name'], title_style))
    story.append(Paragraph(contact_info, contact_style))

    
    if ai_content.get('summary'):
        story.append(Paragraph("PROFESSIONAL SUMMARY", header_style))
        story.append(Paragraph(ai_content['summary'], normal_style))

   
    if user_data.get('skills'):
        story.append(Paragraph("CORE COMPETENCIES", header_style))
        bullets = format_bullets(user_data['skills'], normal_style)
        if bullets: story.append(bullets)

    
    if ai_content.get('experience'):
        story.append(Paragraph("PROFESSIONAL EXPERIENCE", header_style))
        bullets = format_bullets(ai_content['experience'], normal_style)
        if bullets: story.append(bullets)

    
    if ai_content.get('education'):
        story.append(Paragraph("EDUCATION", header_style))
        bullets = format_bullets(ai_content['education'], normal_style)
        if bullets: story.append(bullets)

    
    if ai_content.get('projects'):
        story.append(Paragraph("KEY PROJECTS", header_style))
        bullets = format_bullets(ai_content['projects'], normal_style)
        if bullets: story.append(bullets)

    
    if user_data.get('certifications'):
        story.append(Paragraph("CERTIFICATIONS", header_style))
        bullets = format_bullets(user_data['certifications'], normal_style)
        if bullets: story.append(bullets)

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


st.title("🚀 AI Resume Builder")
st.markdown("*Create a clean, professional resume with AI assistance*")
st.markdown("---")


col1, col2 = st.columns(2)
with col1:
    st.subheader("📝 Personal Information")
    name = st.text_input("Full Name*", placeholder="John Doe")
    email = st.text_input("Email*", placeholder="john.doe@email.com")
    phone = st.text_input("Phone*", placeholder="+1 (555) 123-4567")
    linkedin = st.text_input("LinkedIn Profile")
    github = st.text_input("GitHub Profile")

    st.subheader("🎯 Skills")
    skills = st.text_area("Core Skills*", placeholder="Python, JavaScript, SQL...")

with col2:
    st.subheader("💼 Experience")
    experience_input = st.text_area("Work Experience*", height=100)
    
    st.subheader("🎓 Education")
    education_input = st.text_area("Education Background*", height=100)

st.subheader("📜 Additional Information (Optional)")
certifications = st.text_area("Certifications")
projects = st.text_area("Key Projects")

st.subheader("🤖 AI Enhancement Options")
job_target = st.text_input("Target Job Title")
industry = st.selectbox("Industry", ["Technology","Healthcare","Finance","Education","Marketing","Other"])
experience_level = st.selectbox("Experience Level", ["Entry Level","Mid Level","Senior Level"])
tone = st.selectbox("Resume Tone", ["Professional","Creative","Technical"])


required_fields = [name, email, phone, skills, experience_input, education_input]
if st.button("🎯 Generate Resume"):
    if not all(required_fields):
        st.error("⚠️ Please fill in all required fields marked with *")
    else:
        with st.spinner("🤖 AI is crafting your resume..."):
            user_data = {
                'name': name, 'email': email, 'phone': phone,
                'linkedin': linkedin, 'github': github,
                'skills': skills, 'certifications': certifications, 'projects': projects
            }

            base_context = f"Create clean, professional resume content for a {experience_level} {job_target or 'professional'} in {industry}. Use {tone.lower()} tone. Output only the final content without templates, placeholders, or instructions."

            ai_content = {}
            
            
            summary_prompt = f"""{base_context}
            
            Write a 2-3 sentence professional summary. Focus on:
            - Key skills: {skills}
            - Experience level: {experience_level}
            - Career goals related to {job_target or 'the role'}
            
            Output only the summary text, no formatting or labels."""
            ai_content['summary'] = generate_ai_content(summary_prompt)

            
            exp_prompt = f"""{base_context}
            
            Convert this experience into professional bullet points:
            {experience_input}
            
            Make each bullet point:
            - Start with action verbs
            - Include specific achievements when possible
            - Be concise and impactful
            - No placeholders or template text
            
            Output only the bullet points, one per line."""
            ai_content['experience'] = generate_ai_content(exp_prompt)

            
            edu_prompt = f"""{base_context}
            
            Format this education information professionally:
            {education_input}
            
            Include:
            - Institution name and location
            - Degree and major
            - Graduation year or expected graduation
            - Relevant details (GPA if high, honors, coursework)
            
            Output clean bullet points, no templates or placeholders."""
            ai_content['education'] = generate_ai_content(edu_prompt)

            
            if projects:
                proj_prompt = f"""Convert these projects into professional resume bullet points:

{projects}

Requirements:
- Write 3-5 bullet points maximum
- Each project should have: name, brief description, technologies used, key achievement
- Start with project name followed by description
- Include specific technologies and programming languages
- Mention measurable results when possible
- Write complete sentences
- No template text, placeholders, or incomplete phrases

Example format:
• E-commerce Web Application: Developed a full-stack online store using React, Node.js, and MongoDB with user authentication and payment processing
• Data Analysis Tool: Built a Python application using pandas and matplotlib to analyze sales data, reducing report generation time by 60%
• Mobile Game: Created an iOS game using Swift and SpriteKit, published to App Store with 500+ downloads

Write the project bullet points now:"""
                ai_content['projects'] = generate_ai_content(proj_prompt)

            
            pdf_bytes = create_resume_pdf(user_data, ai_content)

            st.success("✅ Resume generated successfully!")
            st.download_button(
                label="📥 Download Resume PDF",
                data=pdf_bytes,
                file_name=f"{name.replace(' ', '_')}_Resume.pdf",
                mime="application/pdf"
            )