import streamlit as st
import requests
import json
import os
import hashlib

FASTAPI_URL = "http://localhost:8000"
CHAT_LOG_FILE = "qtvp_chat_log.json"

st.set_page_config(page_title="Quantum VPN Chatroom", page_icon="💬", layout="centered")

st.title("🔮 Quantum VPN Chatroom (QTVP Demo)")

# Initialize chat log file if not present
if not os.path.exists(CHAT_LOG_FILE):
    with open(CHAT_LOG_FILE, 'w') as f:
        json.dump([], f)

# User name input
username = st.text_input("Enter your name:", placeholder="e.g., Alice")

if username:
    message = st.text_area("Message:", placeholder="Type your quantum message here...")
    if st.button("Send") and message.strip():
        payload = {
            "kind": "String",
            "bytes": message,
            "sender": username,
            "receiver": "chatroom"
        }

        # Step 1: Create teleporter instance
        resp_create = requests.post(f"{FASTAPI_URL}/teleporter", json=payload)
        try:
            create_json = resp_create.json()
        except:
            create_json = {"status": 500, "msg": "Invalid response from server."}

        # Step 2: Teleport message if creation succeeded
        if create_json.get("status") == 200:
            resp_tp = requests.post(f"{FASTAPI_URL}/teleporter/teleport")
            try:
                tp_json = resp_tp.json()
            except:
                tp_json = {"status": 500, "msg": "Invalid teleport response."}

            if tp_json.get("status") == 200:
                resp_data = requests.get(f"{FASTAPI_URL}/teleporter/data")
                requests.delete(f"{FASTAPI_URL}/teleporter")
                try:
                    data_json = resp_data.json()
                except:
                    data_json = {"status": 500, "msg": "Invalid data response."}

                if data_json.get("status") == 200:
                    with open(CHAT_LOG_FILE, 'r') as f:
                        chat_log = json.load(f)
                    chat_log.append({
                        "sender": data_json.get("sender", username),
                        "message": data_json.get("data", message)
                    })
                    with open(CHAT_LOG_FILE, 'w') as f:
                        json.dump(chat_log, f)
                    st.success(f"{tp_json.get('msg')}")
                else:
                    st.error(f"Data fetch failed: {data_json.get('msg')}")
            else:
                st.error(f"Teleportation failed: {tp_json.get('msg')}")
        else:
            st.error(f"Teleporter creation failed: {create_json.get('msg')}")

    if st.button("🔄 Refresh chat log"):
        st.rerun()

    # Load and display chat log
    with open(CHAT_LOG_FILE, 'r') as f:
        chat_log = json.load(f)

    st.markdown("---")
    st.subheader("💬 Chat Log")

    for entry in chat_log:
        sender = entry["sender"]
        msg = entry["message"]
        color_hash = hashlib.md5(sender.encode()).hexdigest()[:6]
        st.markdown(f"<p style='color:#{color_hash}'><b>{sender}:</b> {msg}</p>", unsafe_allow_html=True)

