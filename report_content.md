# Chatbot Report Documentation

Use this document to help write your 15-page PDF report. It contains the structure, system architecture, flowchart logic, and 20 Sinhala test prompts required by the assignment constraints.

## A. Problem Understanding & Scope
**Objective:** To design and develop a fully offline, local-LLM powered chatbot capable of understanding and responding accurately in the Sinhala language.
**Constraints & Scope:** 
- The system must function entirely without active internet connectivity to ensure data privacy and continuous offline availability.
- It must utilize Ollama for managing and running large language models locally.
- It must feature a user-friendly graphical interface built using the Streamlit framework.
- It must maintain session-based chat history to allow contextual, multi-turn conversations.

## B. System Design & Architecture
The system architecture follows a localized Client-Server model.

1. **Frontend (Client UI):** Built with Streamlit (`app.py`). It provides a professional web-based chat interface. It captures user input in Sinhala, maintains chat history using `st.session_state`, and renders the AI's responses (including streaming text for a better user experience). Custom CSS is injected to make the UI look professional, mirroring modern chat applications.
2. **Backend Engine (API Bridge):** Uses the `ollama` Python library. It acts as the bridge between the Streamlit UI and the local Ollama service. It structures the prompt history, injects a strict System Prompt (instructing the model to only use Sinhala), and handles the API call to localhost.
3. **Local LLM Runtime (Server):** The Ollama service running on `http://localhost:11434`. It executes inference completely offline using an open-weights model (such as `llama3.1` or `gemma2`) that has been pre-downloaded. No external API calls are made during execution.

### Operational Flowchart (Draw this in your report)
1. **Start**
2. User opens Streamlit URL (`localhost:8501`).
3. System initializes `st.session_state` to store chat history.
4. **Input:** User types a message in Sinhala.
5. System appends the user message to the session state array.
6. System formats the message payload: `[System Prompt] + [Chat History] + [New User Message]`.
7. **Process:** System sends the payload via local API to Ollama Engine.
8. Ollama Engine processes the text using the local LLM.
9. **Stream:** Ollama streams the generated Sinhala response back to Streamlit chunk by chunk.
10. Streamlit UI updates the chat interface dynamically.
11. Final response is appended to `st.session_state`.
12. **Wait** for next user input (Loop back to 4).

## C. Implementation Details
*Include snippets of the code from `app.py` in your report. Highlight the `st.session_state` initialization, the custom CSS styling for the professional look, and the `ollama.chat(stream=True)` block.*

## D. Testing & Evaluation (20 Sinhala Prompts)
*Run these 20 prompts through the Streamlit interface while completely disconnected from the internet. Take screenshots of the UI and copy the model's Sinhala responses into your report.*

1. ආයුබෝවන්, ඔබට කොහොමද? *(Hello, how are you?)*
2. ශ්‍රී ලංකාවේ අගනුවර කුමක්ද? *(What is the capital of Sri Lanka?)*
3. අන්තර්ජාලය යනු කුමක්ද? පැහැදිලි කරන්න. *(What is the internet? Explain.)*
4. පරිගණකයක ප්‍රධාන කොටස් මොනවාද? *(What are the main parts of a computer?)*
5. දේශගුණික විපර්යාස ගැන කෙටි රචනාවක් ලියන්න. *(Write a short essay on climate change.)*
6. 10 සහ 15 එකතු කළ විට පිළිතුර කීයද? *(What is the answer when you add 10 and 15?)*
7. හිරු උදාවන්නේ කුමන දිශාවෙන්ද? *(From which direction does the sun rise?)*
8. ජලය සෑදී ඇති මූලද්‍රව්‍ය මොනවාද? *(What elements make up water?)*
9. 'I love my country' යන්න සිංහලට පරිවර්තනය කරන්න. *(Translate 'I love my country' to Sinhala.)*
10. කෘත්‍රිම බුද්ධිය (AI) අපේ ජීවිතවලට බලපාන්නේ කෙසේද? *(How does Artificial Intelligence affect our lives?)*
11. ලෝකයේ විශාලතම සාගරය කුමක්ද? *(What is the largest ocean in the world?)*
12. ප්‍රභාසංශ්ලේෂණය යනු කුමක්ද? *(What is photosynthesis?)*
13. සෞරග්‍රහ මණ්ඩලයේ ග්‍රහලෝක කීයක් තිබේද? *(How many planets are in the solar system?)*
14. සිංහල භාෂාව කතා කරන ප්‍රධාන රට කුමක්ද? *(What is the main country that speaks the Sinhala language?)*
15. මට කේක් එකක් හදන විදිය පියවරෙන් පියවර කියන්න. *(Tell me how to make a cake step by step.)*
16. ශ්‍රී ලංකාවේ ජාතික පුෂ්පය කුමක්ද? *(What is the national flower of Sri Lanka?)*
17. නිවැරදිව අත් සේදීමේ පියවර මොනවාද? *(What are the steps to wash hands correctly?)*
18. සෞඛ්‍ය සම්පන්න ආහාර වේලක වැදගත්කම කුමක්ද? *(What is the importance of a healthy diet?)*
19. ඔබ නිර්මාණය කළේ කවුද? ඔබේ නම කුමක්ද? *(Who created you? What is your name?)*
20. කසළ කළමනාකරණය අපට වැදගත් වන්නේ ඇයි? *(Why is waste management important to us?)*

## E. Offline Compliance + Execution Video
- **Video 1:** Show your computer disconnecting from Wi-Fi/Ethernet. Then open the terminal, run `ollama serve`, and in another terminal run `streamlit run app.py`. 
- **Video 2 (or continued):** Show the Streamlit UI opening in the browser. Type in 5 of the Sinhala prompts above and show the model generating the text in real-time. Upload this video as "Unlisted" to YouTube or Google Drive and paste the clickable link into your PDF report.
