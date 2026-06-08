import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Murder Mystery", page_icon="🔍", layout="wide")
st.title("🔍 Murder Mystery")
st.caption("Interrogate suspects and find the killer")

# Initialize session state
if "game_id" not in st.session_state:
    st.session_state.game_id = None
if "suspects" not in st.session_state:
    st.session_state.suspects = []
if "selected_suspect" not in st.session_state:
    st.session_state.selected_suspect = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = {}
if "game_over" not in st.session_state:
    st.session_state.game_over = False
if "crime_scene" not in st.session_state:
    st.session_state.crime_scene = None

# --- New Game ---
if st.button("🎮 New Game", type="primary"):
    with st.spinner("Generating crime scene and suspects..."):
        response = requests.post(f"{BACKEND_URL}/new-game")
        data = response.json()

    st.session_state.game_id = data["game_id"]
    st.session_state.suspects = data["suspects"]
    st.session_state.crime_scene = data["crime_scene"]
    st.session_state.selected_suspect = None
    st.session_state.chat_history = {}
    st.session_state.game_over = False

# --- Game UI ---
if st.session_state.game_id:

    # Crime scene
    st.subheader("🩸 Crime Scene")
    st.write(st.session_state.crime_scene)
    st.caption(f"Game ID: {st.session_state.game_id}")

    st.divider()

    # Suspects
    st.subheader("🕵️ Suspects")
    cols = st.columns(len(st.session_state.suspects))

    for i, suspect in enumerate(st.session_state.suspects):
        with cols[i]:
            st.markdown(f"**{suspect['name']}**")
            if st.button("Interrogate", key=suspect["suspect_id"]):
                st.session_state.selected_suspect = suspect
                st.rerun()

    st.divider()

    # Interrogation
    if st.session_state.selected_suspect:
        suspect = st.session_state.selected_suspect
        st.subheader(f"💬 Interrogating: {suspect['name']}")

        # Show chat history
        history = st.session_state.chat_history.get(suspect["suspect_id"], [])
        for msg in history:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

        # Question input
        if not st.session_state.game_over:
            question = st.chat_input("Ask a question...")
            if question:
                with st.chat_message("user"):
                    st.write(question)

                with st.spinner("..."):
                    response = requests.post(
                        f"{BACKEND_URL}/ask",
                        json={
                            "game_id": st.session_state.game_id,
                            "suspect_id": suspect["suspect_id"],
                            "question": question
                        }
                    )
                    result = response.json()

                with st.chat_message("assistant"):
                    st.write(result.get("answer"))

                if suspect["suspect_id"] not in st.session_state.chat_history:
                    st.session_state.chat_history[suspect["suspect_id"]] = []

                st.session_state.chat_history[suspect["suspect_id"]].extend([
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": result.get("answer")}
                ])

                st.rerun()

    st.divider()

    # Accusation
    if not st.session_state.game_over:
        st.subheader("⚖️ Make Your Accusation")
        suspect_names = {s["name"]: s["suspect_id"] for s in st.session_state.suspects}
        accused_name = st.selectbox("Who is the killer?", list(suspect_names.keys()))

        if st.button("🔫 Accuse", type="primary"):
            accused_id = suspect_names[accused_name]
            response = requests.post(
                f"{BACKEND_URL}/accuse",
                json={
                    "game_id": st.session_state.game_id,
                    "suspect_id": accused_id
                }
            )
            result = response.json()

            if result.get("correct"):
                st.success(result.get("message"))
                st.balloons()
            else:
                st.error(result.get("message"))

            st.session_state.game_over = True