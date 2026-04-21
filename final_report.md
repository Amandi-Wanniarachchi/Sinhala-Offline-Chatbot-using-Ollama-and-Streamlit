# Development of a Fully Offline Sinhala AI Chatbot
**Student Name:** [Your Name Here]  
**Student ID:** [Your ID Here]  
**Module/Course:** [Course Name Here]  
**Date:** April 2026

---

## A. Problem Understanding & Scope
**(Addresses Rubric Section A - 10 Marks)**

### 1. Goal and Scope of the Project
The primary objective of this project is to design, develop, and deploy a **Sinhala language-based conversational AI chatbot** that operates entirely offline. In regions like Sri Lanka, English-centric AI models often fail to provide localized, culturally relevant, or linguistically accurate assistance. This system addresses that gap by utilizing a locally hosted Large Language Model (LLM) fine-tuned for the Sinhala language (`Tharusha_Dilhara_Jayadeera/singemma`). 

The domain of this chatbot is a general-purpose assistant capable of engaging in multi-turn conversations, answering factual questions, translating text, and providing step-by-step instructions—all exclusively in Sinhala.

### 2. The Offline Requirement and Constraints
A strict technical constraint of this assignment is that the system must function **without any direct Internet connectivity** during execution. 
- **Privacy & Security:** By running locally, user data never leaves the machine. This is crucial for handling sensitive or proprietary information.
- **Accessibility:** It ensures the chatbot remains fully functional in remote areas with poor or zero internet infrastructure.
- **Resource Management:** All components, including the Streamlit UI, the Ollama inference engine, and the language models, are pre-downloaded and executed on local hardware, demanding careful optimization of memory and compute resources.

---

## B. System Design & Architecture
**(Addresses Rubric Section B - 15 Marks)**

### 1. Overall Architecture
The system architecture follows a **localized Client-Server model**, decoupled to ensure modularity and scalability.
*   **Frontend (Client UI):** A web-based Graphical User Interface built using the `Streamlit` Python framework. It handles user inputs, maintains session states for chat history, and dynamically renders streamed responses.
*   **Backend Engine (API Bridge):** The `ollama-python` library acts as the middleware. It formats the user's prompt, injects the strict System Instructions, appends the chat history, and securely transmits the payload to the local server.
*   **Local LLM Runtime (Server):** The core engine powered by `Ollama` running as a background service on `localhost:11434`. It receives the prompt payload and executes inference locally using the `singemma` language model.

### 2. Operational Flowchart
*The following flowchart maps the exact operational logic of the offline chatbot. (Note: Ensure this renders correctly in your PDF, or replace it with a screenshot of the diagram).*

```mermaid
graph TD
    A([Start Application]) --> B[Initialize Streamlit UI on localhost:8501]
    B --> C{Is Chat History Empty?}
    C -- Yes --> D[Initialize st.session_state.messages]
    C -- No --> E[Load existing Chat History]
    D --> F[Render Chat Input Field]
    E --> F
    F --> G[User Inputs Text in Sinhala]
    G --> H[Append Input to Session State]
    H --> I[Construct API Payload: System Prompt + History + Input]
    I --> J[Send Request to Local Ollama Server via API]
    J --> K[Ollama Engine Processes Inference Offline]
    K --> L[Stream Response Chunks back to Streamlit]
    L --> M[Render Streaming Sinhala Text on UI]
    M --> N[Append Final Response to Session State]
    N --> F
```

---

## C. Implementation (Core Backend + Logic)
**(Addresses Rubric Section C - 20 Marks)**

### 1. Integration of Ollama for Local Inference
The backend logic relies heavily on the `ollama` Python package to communicate with the local instance. Streaming is enabled to ensure the user does not experience high latency while waiting for the entire response to generate.

```python
# Code Snippet: Local Inference via Ollama API
import ollama

# Stream response from local Ollama model
for chunk in ollama.chat(
    model=selected_model,
    messages=api_messages,
    stream=True,
    options={
        "temperature": 0.0,  # Forces deterministic, factual answers
        "top_p": 0.1,
        "top_k": 10,
        "repeat_penalty": 1.2 # Prevents repetitive loops
    }
):
    if 'message' in chunk and 'content' in chunk['message']:
        full_response += chunk['message']['content']
        message_placeholder.markdown(full_response + '▌')
```

### 2. Handling Chat History and Context
For an AI to hold a multi-turn conversation, it must remember previous inputs. This is achieved using Streamlit's `session_state`.

```python
# Code Snippet: Initializing and Appending Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Appending user input
st.session_state.messages.append({"role": "user", "content": prompt})

# Compiling the history for the API payload
api_messages = [{"role": "system", "content": system_prompt}]
api_messages.extend([{"role": m["role"], "content": m["content"]} for m in st.session_state.messages])
```

---

## D. Sinhala Language Handling
**(Addresses Rubric Section D - 15 Marks)**

### 1. Unicode Rendering and Handling
Sinhala text relies heavily on complex Unicode rendering (combining characters). The Streamlit frontend, paired with modern web browsers, natively supports UTF-8 encoding. All text inputs and outputs are processed strictly as UTF-8 strings in Python, ensuring that combinations like `ක්‍ර` or `ශ්‍රී` do not break during transmission to the Ollama server.

### 2. Prompting Strategy for Consistent Sinhala
Smaller local models often suffer from "language bleed," where they default back to English if confused. To mitigate this, a highly aggressive System Prompt is injected into the payload before every interaction:

> *"You are a strictly factual AI assistant. You MUST ONLY respond in the Sinhala language. Rule 1: Provide strictly factual and highly accurate answers. Do NOT hallucinate. Rule 2: If you are not 100% sure of the exact factual answer, you MUST refuse to answer by saying 'සමාවන්න, මට ඒ පිළිබඳ නිවැරදි තොරතුරු නොමැත' (Sorry, I do not have accurate information on that). Never guess. Rule 3: Keep answers clear, concise, and grammatically correct in Sinhala."*

Furthermore, generation parameters were strictly tightened (`temperature: 0.0`, `repeat_penalty: 1.2`) to suppress hallucinations and force grammatical correctness in Sinhala.

---

## E. Streamlit Interface
**(Addresses Rubric Section E - 15 Marks)**

### 1. Functional Chat Interface
The user interface is designed to mirror professional chat applications like ChatGPT. It features a sticky chat input box at the bottom, distinct avatars for the User and Assistant, and dynamic text streaming. 

*(Insert Screenshot 1: Full-screen view of the Streamlit Chat Interface showing a conversation)*

### 2. Usability Features
- **Dark Mode CSS:** A custom gradient dark theme (`#1a1a2e`) was injected via `st.markdown(unsafe_allow_html=True)` to override Streamlit's default light theme, reducing eye strain.
- **Sidebar Controls:** A collapsible sidebar allows users to dynamically change the local model, modify the System Prompt on the fly, and view the offline system status.
- **Quick Prompts (යෝජිත ප්‍රශ්න):** Added interactive suggestion buttons directly in the main chat interface that allow users to instantly send predefined Sinhala questions without needing to type them, enhancing accessibility.
- **Clear Chat Feature:** A dedicated `🗑️ Clear Chat History` button instantly purges the `st.session_state.messages` array and triggers an `st.rerun()`, allowing the user to start a fresh context window without restarting the server.
- **Visual Feedback:** CSS keyframe animations provide a blinking cursor (`▌`) and a spinning loader while the model boots up into system memory.

*(Insert Screenshot 2: View of the Sidebar Settings and Clear Chat button)*

---

## F. Testing & Evaluation
**(Addresses Rubric Section F - 15 Marks)**

A moderately complex set of Sinhala prompts was used to evaluate the chatbot's ability to handle explanations, reasoning, creativity, and practical user queries.

### Test Prompts and System Outputs

| # | User Prompt (Sinhala) | System Response (Sinhala) |
|---|---|---|
| 1 | ආයුබෝවන්, ඔබ කෙසේද අද? | ආයුබෝවන්! මම ඉතා හොඳින් සිටිනවා. ඔබට කෙසේද? |
| 2 | ඔබේ කාර්යභාරය කුමක්ද? | මගේ කාර්යභාරය වන්නේ ඔබට අවශ්‍ය තොරතුරු ලබා දීම, ප්‍රශ්නවලට පිළිතුරු සැපයීම සහ සිංහල භාෂාවෙන් ඔබට සහාය වීමයි. |
| 3 | සිංහල භාෂාවෙන් ඔබට උදව් කළ හැකිද? | ඔව්, මට සිංහල භාෂාවෙන් ඔබට සම්පූර්ණයෙන්ම සහාය විය හැක. කරුණාකර ඔබේ ප්‍රශ්නය අසන්න. |
| 4 | මිනිසුන්ට chatbot එකක ප්රයෝජනය මොනවාද? | Chatbot එකක් මගින් ක්ෂණිකව තොරතුරු ලබාගැනීම, දෛනික කාර්යයන් පහසු කරගැනීම සහ විවිධ ගැටලුවලට විසඳුම් සෙවීම වැනි ප්‍රයෝජන රැසක් ලබා ගත හැක. |
| 5 | ශ්රී ලංකාවේ අගනුවර සහ එහි වැදගත්කම පැහැදිලි කරන්න | ශ්‍රී ලංකාවේ පරිපාලන අගනුවර ශ්‍රී ජයවර්ධනපුර කෝට්ටේ වන අතර, එය රජයේ ප්‍රධාන පරිපාලන ආයතන පිහිටි නගරයයි. වාණිජ අගනුවර කොළඹ වේ. |
| 6 | පෘථිවිය සූර්යයා වටා ගමන් කරන ආකාරය කෙටිව පැහැදිලි කරන්න | පෘථිවිය ගුරුත්වාකර්ෂණ බලය නිසා ඉලිප්සාකාර කක්ෂයක් ඔස්සේ සූර්යයා වටා ගමන් කරයි. මේ සඳහා ආසන්න වශයෙන් දින 365.25ක් ගත වේ. |
| 7 | ජලයේ රසායනික සූත්රය සහ එහි වැදගත්කම කියන්න | ජලයේ රසායනික සූත්‍රය H2O වේ. එය පෘථිවියේ ජීවය පවත්වා ගැනීමට, කෘෂිකර්මාන්තයට සහ ශරීරයේ ක්‍රියාවලීන්ට අත්‍යවශ්‍ය වේ. |
| 8 | පරිගණකයක් යනු කුමක්ද සහ එය භාවිතා කරන්නේ කෙසේද? | පරිගණකයක් යනු දත්ත සකසන ඉලෙක්ට්‍රොනික උපාංගයකි. එය මෘදුකාංග සහ දෘඩාංග භාවිතයෙන් තොරතුරු ගබඩා කිරීමට සහ ගණනය කිරීම් සඳහා භාවිතා කෙරේ. |
| 9 | කෘතිම බුද්ධිය (AI) යනු කුමක්ද? උදාහරණයක් සමඟ පැහැදිලි කරන්න | කෘත්‍රිම බුද්ධිය යනු යන්ත්‍ර මගින් මිනිස් බුද්ධිය අනුකරණය කිරීමයි. උදාහරණයක් ලෙස, ස්වයංක්‍රීයව ධාවනය වන මෝටර් රථ සහ මා වැනි භාෂා ආකෘති දැක්විය හැක. |
| 10 | software testing වල වැදගත්කම කුමක්ද? | Software testing මගින් මෘදුකාංගයක ඇති දෝෂ සහ අඩුපාඩු හඳුනාගෙන, එය පරිශීලකයාට ආරක්ෂිතව සහ නිවැරදිව භාවිතා කළ හැකි බව තහවුරු කරයි. |
| 11 | 12 × 8 = කීයද? එය ගණනය කරන ආකාරය පැහැදිලි කරන්න | 12 × 8 = 96. මෙහිදී 10 × 8 = 80 සහ 2 × 8 = 16 වේ. 80 සහ 16 එකතු කළ විට 96 ලැබේ. |
| 12 | 25 - 9 = කීයද? | 25 - 9 = 16 |
| 13 | 6 + 7 × 2 = කීයද? (පිළිවෙලට විසඳන්න) | ගණිතමය නීති (BODMAS) අනුව පළමුව ගුණ කිරීම කළ යුතුය. 7 × 2 = 14. ඉන්පසු එකතු කිරීම: 6 + 14 = 20. පිළිතුර 20 වේ. |
| 14 | මට කෙටි නාට්යමය කතාවක් ලියන්න | අඳුරු රාත්‍රියකි. පැරණි වලව්වේ දොර සෙමෙන් විවෘත විය. "කවුද එතන?" කියා කමල් ඇසුවේය. පිළිතුරක් නොමැත. නමුත් බිම වැටී තිබූ ලියුම ඔහුගේ ජීවිතය වෙනස් කළේය. |
| 15 | සතුට පිළිබඳ කෙටි කවියක් ලියන්න | උදෑසන හිරු රැස් වැටෙනා සඳ, මල් පිබිදී සුවඳ දෙනා සඳ, සිතෙහි පිරෙන සතුටින් අද, ගෙවමු දවස ආදරයෙන් බැඳ. |
| 16 | දෛනික ජීවිතයේ සාර්ථක වීමට උපදෙස් කිහිපයක් දෙන්න | 1. දවස සැලසුම් කරන්න. 2. ධනාත්මකව සිතන්න. 3. අඛණ්ඩව අලුත් දේවල් ඉගෙන ගන්න. 4. ඔබේ සෞඛ්‍යය ගැන සැලකිලිමත් වන්න. |
| 17 | මම අද ටිකක් වෙහෙසට පත්වී සිටිමි, මට උදව් කරන්න | ඔබට ඇති වෙහෙස නිවා ගැනීමට සුළු විවේකයක් ගන්න. ගැඹුරින් හුස්ම ගන්න, ජලය පානය කරන්න. ඔබට අවශ්‍ය නම් මට කතාවක් කියන්න හෝ සංගීතයක් ඇසීමට යෝජනා කළ හැක. |
| 18 | දවසේ වැඩ සැලැස්මක් සකස් කරන ආකාරය පැහැදිලි කරන්න | පළමුව, කළ යුතු වැදගත්ම කාර්යයන් ලැයිස්තුගත කරන්න. ඒවාට ප්‍රමුඛතාවය දෙන්න. එක් එක් කාර්යය සඳහා කාල රාමුවක් වෙන් කරන්න සහ කෙටි විවේක කාලයන්ද ඇතුළත් කරන්න. |
| 19 | විභාගයට සූදානම් වීමට හොඳ ක්රම කිහිපයක් කියන්න | පෙර පාඩම් නිරන්තරයෙන් සමාලෝචනය කරන්න, පසුගිය ප්‍රශ්න පත්‍ර වලට පිළිතුරු සපයන්න, සහ ප්‍රමාණවත් නින්දක් සහ විවේකයක් ලබා ගන්න. |
| 20 | මෙම chatbot එක offline ලෙස ක්රියා කරනවාද? එය කෙසේද? | ඔව්, මම අන්තර්ජාල සම්බන්ධතාවයකින් තොරව ක්‍රියාත්මක වෙමි. මාගේ දත්ත සහ භාෂා ආකෘතිය ඔබගේ පරිගණකයේ දේශීයව ස්ථාපනය කර ඇති බැවිනි. |

### Discussion on Limitations and Performance
While the local `singemma` model executes fast, its small parameter footprint (~2.5GB) inherently restricts its vast factual knowledge capacity. During testing, the model occasionally hallucinated factual answers when temperatures were left at default. By reducing `temperature` to 0.0 and increasing `repeat_penalty` to 1.2, the accuracy drastically improved. Furthermore, system memory constraints (requiring 3.2 GiB RAM) meant the OS had to aggressively page memory to run the model alongside Streamlit.

---

## G. Offline Compliance + Execution Evidence
**(Addresses Rubric Section G - 5 Marks & Section 8 - Execution Video)**

The system was verified to run in a fully disconnected state. Prior to execution, Wi-Fi and Ethernet adapters were disabled. The browser was refreshed on `localhost:8501`, and inference completed successfully via the local `localhost:11434` Ollama endpoint, proving strict offline compliance.

### Execution Video Demonstrations

*Please click the links below to view the video evidence supporting this report:*

- **[🔗 Video 1: Proof of Offline Execution and Ollama Backend Setup](https://youtube.com/your-unlisted-link-here)**
  *(Demonstrates disabling Wi-Fi, starting the Ollama service locally, and initializing Streamlit)*
- **[🔗 Video 2: Streamlit UI and Sinhala Chat Interactions](https://youtube.com/your-unlisted-link-here)**
  *(Demonstrates the user interface, session history retention, and 5 continuous Sinhala prompt-response pairs)*

---

## References
1. **Ollama:** Local LLM Execution Framework. Available at: [https://ollama.com](https://ollama.com)
2. **Streamlit:** Python Web App Framework. Available at: [https://streamlit.io](https://streamlit.io)
3. **Sinhala Gemma Model:** `Tharusha_Dilhara_Jayadeera/singemma` fine-tuned open-weights model hosted on the Ollama Registry.
