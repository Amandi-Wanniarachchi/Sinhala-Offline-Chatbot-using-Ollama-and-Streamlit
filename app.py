import streamlit as st
import ollama
import time
import json
import os
from datetime import datetime
from pathlib import Path

# ==========================================
# Chat History Management Functions
# ==========================================
CHAT_HISTORY_DIR = Path("chat_history")
CHAT_HISTORY_DIR.mkdir(exist_ok=True)

def save_chat_history(messages, filename=None):
    """Save chat history to a JSON file."""
    if not messages:
        return None
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Get first user message as title (first 30 chars)
        first_message = next((m["content"] for m in messages if m["role"] == "user"), "Chat")[:30]
        filename = f"chat_{timestamp}_{first_message[:20]}.json"
    
    filepath = CHAT_HISTORY_DIR / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "messages": messages
        }, f, ensure_ascii=False, indent=2)
    return filename

def load_chat_history(filename):
    """Load a specific chat history file."""
    filepath = CHAT_HISTORY_DIR / filename
    if filepath.exists():
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("messages", [])
    return []

def get_available_conversations():
    """Get list of available conversation files."""
    conversations = []
    for file in sorted(CHAT_HISTORY_DIR.glob("*.json"), reverse=True):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                timestamp = data.get("timestamp", "")
                message_count = len(data.get("messages", []))
                conversations.append({
                    "filename": file.name,
                    "timestamp": timestamp,
                    "message_count": message_count,
                    "display_name": file.stem.replace("chat_", "").replace("_", " ")
                })
        except:
            pass
    return conversations

def delete_chat_history(filename):
    """Delete a chat history file."""
    filepath = CHAT_HISTORY_DIR / filename
    if filepath.exists():
        os.remove(filepath)
        return True
    return False

# ==========================================
# Page Configuration & Professional Styling
# ==========================================
st.set_page_config(
    page_title="Sinhala AI Assistant",
    page_icon="🌙",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for a professional dark theme
st.markdown("""
<style>
    /* Main background and text - Dark Theme */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f0f23 100%);
        color: #e2e8f0;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Override Streamlit's default light theme */
    .st-emotion-cache-1y4p8pa {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f0f23 100%) !important;
    }
    
    /* Chat message container styling - Dark Theme */
    .stChatMessage {
        border-radius: 16px;
        padding: 18px;
        margin-bottom: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.1);
        transition: all 0.3s ease;
    }
    
    .stChatMessage:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.4);
    }
    
    /* User message styling - Dark Theme */
    [data-testid="chatAvatarIcon-user"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Assistant message styling - Dark Theme */
    [data-testid="chatAvatarIcon-assistant"] {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        box-shadow: 0 4px 12px rgba(245, 87, 108, 0.4);
    }
    
    /* Chat input styling - Dark Theme */ 
    .stChatInputContainer {
        border-radius: 24px !important;
        border: 2px solid rgba(255,255,255,0.2) !important;
        background: rgba(255,255,255,0.05) !important;
        backdrop-filter: blur(10px) !important;
        box-shadow: 0 8px 24px rgba(0,0,0,0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    .stChatInputContainer:hover {
        border-color: rgba(255,255,255,0.4) !important;
        box-shadow: 0 12px 32px rgba(0,0,0,0.4) !important;
    }
    
    .stChatInputContainer textarea {
        color: #e2e8f0 !important;
        background: transparent !important;
    }
    
    .stChatInputContainer textarea::placeholder {
        color: rgba(226, 232, 240, 0.6) !important;
    }
    
    /* Headers - Dark Theme */
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        font-size: 2.5rem;
        text-align: center;
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    
    .caption-text {
        font-size: 1.1rem;
        color: rgba(226, 232, 240, 0.8);
        margin-bottom: 2rem;
        text-align: center;
        font-weight: 400;
    }
    
    /* Sidebar styling - Dark Theme */
    .stSidebar {
        background: linear-gradient(180deg, #2d3748 0%, #1a202c 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.1) !important;
    }
    
    .stSidebar .stSelectbox, .stSidebar .stTextArea {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }
    
    .stSidebar .stSelectbox:hover, .stSidebar .stTextArea:hover {
        border-color: rgba(255,255,255,0.3) !important;
    }
    
    .stSidebar label {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }
    
    .stSidebar .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        color: white !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stSidebar .stButton button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Status indicator */
    .stSidebar .stCaption {
        color: #48bb78 !important;
        font-weight: 600 !important;
    }
    
    /* Loading indicator styling */
    .stSpinner {
        color: #667eea !important;
    }
    
    /* Error messages */
    .stError {
        background: rgba(245, 87, 108, 0.1) !important;
        border: 1px solid rgba(245, 87, 108, 0.3) !important;
        border-radius: 8px !important;
        color: #fca5a5 !important;
    }
    
    /* Success messages */
    .stSuccess {
        background: rgba(72, 187, 120, 0.1) !important;
        border: 1px solid rgba(72, 187, 120, 0.3) !important;
        border-radius: 8px !important;
        color: #9ae6b4 !important;
    }
    
    /* Caption text for response time */
    .stCaption {
        color: rgba(226, 232, 240, 0.6) !important;
        font-size: 0.85rem !important;
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255,255,255,0.1);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    /* Animation for loading cursor */
    @keyframes blink {
        0%, 50% { opacity: 1; }
        51%, 100% { opacity: 0; }
    }
    
    .blinking-cursor {
        animation: blink 1s infinite;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# Application Header
# ==========================================
st.markdown("""
<div style="text-align: center; padding: 2rem 0;">
    <h1>🌙 Sinhala AI Assistant</h1>
    <p class='caption-text'>Powered by Local Ollama Models — Fully Offline Mode</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# Sidebar Configuration
# ==========================================
with st.sidebar:
    st.header("⚙️ Settings")
    st.markdown("Configure your offline language model.")
    
    # Model Selection
    selected_model = st.selectbox(
        "Select Model", 
        ["singemma", "gemma2", "mistral"],
        index=0,
        help="Select the local model running on Ollama. Note: First response may take 30-60 seconds on first load as the model loads into memory. Subsequent responses are faster."
    )
    
    st.divider()
    
    # System Instructions Control
    system_prompt = st.text_area(
        "System Prompt", 
        "You are a strictly factual AI assistant. You MUST ONLY respond in the Sinhala language.\n"
        "Rule 1: Provide strictly factual and highly accurate answers. Do NOT hallucinate.\n"
        "Rule 2: If you are not 100% sure of the exact factual answer, you MUST refuse to answer by saying 'සමාවන්න, මට ඒ පිළිබඳ නිවැරදි තොරතුරු නොමැත' (Sorry, I do not have accurate information on that). Never guess.\n"
        "Rule 3: Keep answers clear, concise, and grammatically correct in Sinhala.",
        height=180
    )
    
    st.divider()
    
    
    
    # Clear Chat History Button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    
    # Past Conversations Section
    st.subheader("📚 Past Conversations")
    conversations = get_available_conversations()
    
    if conversations:
        # Create tabs for viewing/managing conversations
        conv_tab1, conv_tab2 = st.tabs(["View", "Delete"])
        
        with conv_tab1:
            selected_conv = st.selectbox(
                "Load a conversation:",
                options=range(len(conversations)),
                format_func=lambda i: f"{conversations[i]['display_name'][:40]} ({conversations[i]['message_count']} messages)",
                key="conv_selector"
            )
            
            if st.button("📂 Load Conversation", use_container_width=True):
                loaded_messages = load_chat_history(conversations[selected_conv]["filename"])
                if loaded_messages:
                    st.session_state.messages = loaded_messages
                    st.session_state.current_conversation = conversations[selected_conv]["filename"]
                    st.success(f"✅ Loaded {len(loaded_messages)} messages")
                    st.rerun()
        
        with conv_tab2:
            delete_conv = st.selectbox(
                "Delete a conversation:",
                options=range(len(conversations)),
                format_func=lambda i: f"{conversations[i]['display_name'][:40]}",
                key="delete_conv_selector"
            )
            
            if st.button("🗑️ Delete Selected", use_container_width=True, type="secondary"):
                if delete_chat_history(conversations[delete_conv]["filename"]):
                    st.success("✅ Conversation deleted")
                    st.rerun()
    else:
        st.info("No past conversations yet. Start chatting to save conversations!")
        
    st.markdown("---")
    st.caption("🌙 Dark Mode Active | 🟢 Offline Mode Active")

# ==========================================
# Session State Initialization
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_conversation" not in st.session_state:
    st.session_state.current_conversation = None

# Display existing chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==========================================
# Chat Interface & Model Interaction
# ==========================================

selected_prompt = None

st.markdown("<br>", unsafe_allow_html=True)

# Keep it expanded when chat is empty, collapse it after chat starts to save space
is_expanded = len(st.session_state.messages) == 0
with st.expander("💡 යෝජිත ප්‍රශ්න (Click to view Suggested Questions)", expanded=is_expanded):
    st.markdown("පහත ප්‍රශ්න වලින් එකක් තෝරන්න (Select one of the questions below):")
    questions = [
        "ආයුබෝවන්, ඔබ කෙසේද අද?",
        "ඔබේ කාර්යභාරය කුමක්ද?",
        "සිංහල භාෂාවෙන් ඔබට උදව් කළ හැකිද?",
        "මිනිසුන්ට chatbot එකක ප්‍රයෝජනය මොනවාද?",
        "ශ්‍රී ලංකාවේ අගනුවර සහ එහි වැදගත්කම පැහැදිලි කරන්න",
        "පෘථිවිය සූර්යයා වටා ගමන් කරන ආකාරය කෙටිව පැහැදිලි කරන්න",
        "ජලයේ රසායනික සමීකරණය නම් කරන්න.",
        "පරිගණකයක් යනු කුමක්ද සහ එය භාවිතා කරන්නේ කෙසේද?",
        "කෘතිම බුද්ධිය (AI) යනු කුමක්ද? උදාහරණයක් සමඟ පැහැදිලි කරන්න",
        "software testing වල වැදගත්කම කුමක්ද?",
        "12 × 8  කීයද?",
        "25 - 9  කීයද?",
        "6 + 7 × 2  කීයද? (පිළිවෙලට විසඳන්න)",
        "මට කෙටි නාට්‍යමය කතාවක් ලියන්න",
        "සතුට පිළිබඳ කෙටි කවියක් ලියන්න",
        "දෛනික ජීවිතයේ සාර්ථක වීමට උපදෙස් කිහිපයක් දෙන්න",
        "මම අද ටිකක් වෙහෙසට පත්වී සිටිමි, මට උදව් කරන්න",
        "දවසේ වැඩ සැලැස්මක් සකස් කරන ආකාරය පැහැදිලි කරන්න",
        "විභාගයට සූදානම් වීමට හොඳ ක්‍රම කිහිපයක් කියන්න",
        "මෙම chatbot එක offline ලෙස ක්‍රියා කරනවාද? එය කෙසේද?"
    ]
    
    # Display questions in 2 columns for a cleaner look
    col1, col2 = st.columns(2)
    for i, q in enumerate(questions):
        with col1 if i % 2 == 0 else col2:
            if st.button(q, use_container_width=True, key=f"btn_{i}"):
                selected_prompt = q
                
st.markdown("<br><br>", unsafe_allow_html=True)
user_input = st.chat_input("ඔබේ ප්‍රශ්නය මෙහි ඇතුළත් කරන්න (Type your question here)...")
prompt = user_input or selected_prompt

if prompt:
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # Add assistant response placeholder to chat history
        st.session_state.messages.append({"role": "assistant", "content": ""})
        
        # Stop Generation button container
        stop_container = st.empty()
        with stop_container:
            # Clicking this button triggers a rerun, effectively stopping the loop below.
            st.button("🛑 Stop Generating", key=f"stop_btn_{len(st.session_state.messages)}")
            
        # Prepare messages array for Ollama API
        # Include the system prompt as the first message to enforce Sinhala
        api_messages = [{"role": "system", "content": system_prompt}]
        # Exclude the placeholder we just added!
        api_messages.extend([{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]])
        
        try:
            # Show loading indicator
            with message_placeholder.container():
                st.markdown("""
                <div style="display: flex; align-items: center; gap: 10px; color: #667eea; font-weight: 500;">
                    <div style="width: 20px; height: 20px; border: 2px solid rgba(102, 126, 234, 0.3); border-top: 2px solid #667eea; border-radius: 50%; animation: spin 1s linear infinite;"></div>
                    <span>Generating response... (This may take 30-60 seconds on first load)</span>
                </div>
                <style>
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
                </style>
                """, unsafe_allow_html=True)
            
            start_time = time.time()
            response_started = False
            
            # Stream response from local Ollama model
            for chunk in ollama.chat(
                model=selected_model,
                messages=api_messages,
                stream=True,
                options={
                    "temperature": 0.0,
                    "top_p": 0.1,
                    "top_k": 10,
                    "repeat_penalty": 1.2
                }
            ):
                # Ensure the chunk contains a 'message' and 'content' key
                if 'message' in chunk and 'content' in chunk['message']:
                    full_response += chunk['message']['content']
                    
                    # Continuously update the session state so if interrupted, partial response is saved
                    st.session_state.messages[-1] = {"role": "assistant", "content": full_response}
                    # Force Streamlit to recognize the mutation to prevent history loss on next rerun
                    st.session_state["messages"] = st.session_state.messages
                    
                    # Show first response with loading indicator
                    if not response_started:
                        message_placeholder.empty()
                        response_started = True
                    
                    # Update with streaming text and blinking cursor
                    message_placeholder.markdown(full_response + '<span class="blinking-cursor">▌</span>', unsafe_allow_html=True)
            
            # Finalize the markdown string without the blinking cursor
            message_placeholder.markdown(full_response)
            elapsed_time = time.time() - start_time
            st.caption(f"⏱️ Response generated in {elapsed_time:.1f} seconds")
            
            # Auto-save chat history
            save_chat_history(st.session_state.messages)
            
            # Remove the Stop button after successful generation
            stop_container.empty()
            
        except Exception as e:
            st.error(f"⚠️ Error communicating with Ollama: {e}\n\nPlease ensure the Ollama app is running and the model '{selected_model}' is installed locally.")
