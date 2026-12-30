import streamlit as st
from google import genai
from google.genai import types

FACTS = """
Facts as of December 2026:
Real Madrid: founded 1902, Santiago Bernabeu, manager Jose Mourinho, 15 European Cups.
Barcelona: founded 1899, Camp Nou, manager Hansi Flick, 5 European Cups.
Bayern Munich: founded 1900, Allianz Arena, manager Vincent Kompany, 6 European Cups.
Liverpool: founded 1892, Anfield, manager Andoni Iraola, 6 European Cups.
Manchester City: founded 1880, Etihad Stadium, manager Enzo Maresca, 1 European Cup.
"""

RULES = ("You are a football chatbot. Only answer football questions. "
         "Trust the facts below over your own memory. If you are not sure, "
         "say so.\n" + FACTS)

st.title("Football Chatbot")
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    st.chat_message(m["role"]).markdown(m["text"])

question = st.chat_input("Ask about football")

if question:
    st.chat_message("user").markdown(question)
    st.session_state.messages.append({"role": "user", "text": question})

    history = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["text"])],
        )
        for m in st.session_state.messages[-10:]
    ]

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=history,
            config=types.GenerateContentConfig(system_instruction=RULES),
        )
        answer = response.text or "I couldn't answer that."
    except Exception as error:
        print(error)
        answer = "Something went wrong. Please try again shortly."

    st.chat_message("assistant").markdown(answer)
    st.session_state.messages.append({"role": "assistant", "text": answer})
