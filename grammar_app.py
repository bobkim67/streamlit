import streamlit as st
import google.generativeai as genai
import textwrap

# --- Page Configuration ---
st.set_page_config(
    page_title="Personal English Grammar Tutor",
    page_icon="🎓",
    layout="wide"
)

# --- Custom Styles ---
st.markdown("""
<style>
    .big-font {
        font-size: 1.2rem !important;
        line-height: 1.6;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        font-weight: bold;
    }
    .question-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 5px solid #4e8cff;
    }
    .feedback-box-correct {
        background-color: #d4edda;
        color: #155724;
        padding: 15px;
        border-radius: 8px;
        margin-top: 15px;
        border: 1px solid #c3e6cb;
    }
    .feedback-box-incorrect {
        background-color: #f8d7da;
        color: #721c24;
        padding: 15px;
        border-radius: 8px;
        margin-top: 15px;
        border: 1px solid #f5c6cb;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.header("⚙️ Configuration")
    
    api_key = st.text_input(
        "Enter Google Gemini API Key",
        type="password",
        help="Get your API key from Google AI Studio"
    )
    
    st.divider()
    
    st.subheader("📚 Learning Options")
    
    topic = st.selectbox(
        "Select Grammar Topic",
        [
            "Basic Tenses (Present, Past, Future)",
            "Continuous Tenses",
            "Perfect Tenses",
            "Articles (a, an, the)",
            "Prepositions (in, on, at, by)",
            "Modal Verbs (can, must, should)",
            "Conditionals (If clauses)",
            "Passive Voice",
            "Business English Phrases"
        ]
    )
    
    difficulty = st.select_slider(
        "Select Difficulty",
        options=["Beginner", "Intermediate", "Advanced"],
        value="Intermediate"
    )
    
    st.divider()
    st.markdown("Made with ❤️ using **Gemini 3 Flash Preview**")

# --- Initial State ---
if "current_question" not in st.session_state:
    st.session_state.current_question = None
if "user_answer" not in st.session_state:
    st.session_state.user_answer = ""
if "feedback" not in st.session_state:
    st.session_state.feedback = None
if "correct_answer" not in st.session_state:
    st.session_state.correct_answer = None

# --- Gemini API Setup ---
def get_gemini_response(prompt):
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar.")
        return None
    
    try:
        genai.configure(api_key=api_key)
        # Use the requested model
        model = genai.GenerativeModel('gemini-3-flash-preview')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None

# --- Main Interface ---
st.title("🎓 AI English Grammar Tutor")
st.markdown(f"Practice **{topic}** at **{difficulty}** level.")

# Generate Question Button
if st.button("✨ Generate New Question", type="primary"):
    # Clear previous state
    st.session_state.feedback = None
    st.session_state.user_answer = ""
    st.session_state.correct_answer = None
    
    prompt = f"""
    Act as an expert English teacher.
    Create a single multiple-choice grammar question about '{topic}' for a '{difficulty}' level student.
    
    Format the output strictly as follows:
    Question: [The question text]
    A) [Option A]
    B) [Option B]
    C) [Option C]
    D) [Option D]
    Correct Answer: [Option Letter only, e.g., A]
    Explanation: [Brief explanation of why it is correct]
    """
    
    with st.spinner("Generating question..."):
        response_text = get_gemini_response(prompt)
        if response_text:
            # Parse the response (simple parsing for demonstration)
            lines = response_text.strip().split('\n')
            question_data = {'options': []}
            
            for line in lines:
                line = line.strip()
                if line.startswith("Question:"):
                    question_data['question'] = line.replace("Question:", "").strip()
                elif line.startswith("A)") or line.startswith("B)") or line.startswith("C)") or line.startswith("D)"):
                    question_data['options'].append(line)
                elif line.startswith("Correct Answer:"):
                    question_data['correct'] = line.replace("Correct Answer:", "").strip()
                elif line.startswith("Explanation:"):
                    question_data['explanation'] = line.replace("Explanation:", "").strip()
            
            st.session_state.current_question = question_data

# Display Question
if st.session_state.current_question:
    q_data = st.session_state.current_question
    
    st.markdown(f"""
    <div class="question-box">
        <h3>{q_data.get('question', 'Error parsing question')}</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Options
    options = q_data.get('options', [])
    selected_option = st.radio("Choose the correct answer:", options, key="option_radio")
    
    # Check Answer Button
    if st.button("Check Answer"):
        if selected_option:
            selected_letter = selected_option.split(')')[0]
            correct_letter = q_data.get('correct', '').split(')')[0] # Handle cases where API returns "A)" or just "A"
            
            if selected_letter.strip().upper() == correct_letter.strip().upper():
                st.session_state.feedback = "correct"
            else:
                st.session_state.feedback = "incorrect"
        else:
            st.warning("Please select an option.")

    # Feedback Display
    if st.session_state.feedback == "correct":
        st.markdown(f"""
        <div class="feedback-box-correct">
            <h3>✅ Correct!</h3>
            <p>{q_data.get('explanation', '')}</p>
        </div>
        """, unsafe_allow_html=True)
        st.balloons()
        
    elif st.session_state.feedback == "incorrect":
        st.markdown(f"""
        <div class="feedback-box-incorrect">
            <h3>❌ Incorrect</h3>
            <p>The correct answer is <strong>{q_data.get('correct', '')}</strong>.</p>
            <p>{q_data.get('explanation', '')}</p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("Generated by Gemini 3 Flash Preview • Streamlit App")
