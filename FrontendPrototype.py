import streamlit as st
import random
import time
import math
import json
import traceback
import numpy as np
import matplotlib.pyplot as plt

# -------------------------------
#  PAGE CONFIG
# -------------------------------
st.set_page_config(
    page_title="Lord Have Mercy — Quantum Teleportation",
    page_icon="🧬",
    layout="centered"
)

st.title("🌀 Quantum Teleportation Visualizer")
st.caption("Simulating data teleportation between Alice and Bob ⚛️")

# -------------------------------
#  CHAT + SESSION SETUP
# -------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

def add_message(role, content):
    st.session_state.messages.append({"role": role, "content": content})

# -------------------------------
#  SIMPLE ENCRYPTION
# -------------------------------
def encrypt(data: str):
    offset = random.randint(1, 50)
    encoded = ''.join([chr(ord(c) ^ (offset + i)) for i, c in enumerate(data)])
    return offset, encoded

def decrypt(data: str, offset: int):
    return ''.join([chr(ord(c) ^ (offset + i)) for i, c in enumerate(data)])

# -------------------------------
#  VISUAL TELEPORTATION ANIMATION
# -------------------------------
def teleport_animation(message, offset, encoded):
    st.markdown("### ✨ Initiating Quantum Teleportation Protocol...")
    stages = [
        "Encoding qubits...",
        "Entangling Alice and Bob...",
        "Transmitting quantum state...",
        "Decoding received signal...",
        "Reconstructing original data..."
    ]
    progress = st.progress(0)
    status = st.empty()

    for i, stage in enumerate(stages):
        status.markdown(f"**{stage}**")
        progress.progress((i + 1) / len(stages))
        time.sleep(1.2)

    st.success("Teleportation Complete ✅")
    st.balloons()
    st.markdown(f"**Original Message:** `{message}`")
    st.markdown(f"**Offset Used:** `{offset}`")
    st.markdown(f"**Encoded Stream:** `{encoded}`")

# -------------------------------
#  CHAT UI
# -------------------------------
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.chat_message("user").write(msg["content"])
    else:
        st.chat_message("assistant").write(msg["content"])

user_input = st.chat_input("Type a message, or /help for commands")

if user_input:
    add_message("user", user_input)

    try:
        if user_input.startswith("/help"):
            reply = (
                "**Available Commands:**\n"
                "- `/encrypt <message>` — Encrypt and teleport your message.\n"
                "- `/decrypt <offset> <encoded>` — Decrypt a teleported string.\n"
                "- `/clear` — Reset the chat.\n"
            )
            add_message("assistant", reply)

        elif user_input.startswith("/clear"):
            st.session_state.messages = []
            st.rerun()

        elif user_input.startswith("/encrypt"):
            msg = user_input.replace("/encrypt", "").strip()
            if not msg:
                add_message("assistant", "Usage: `/encrypt <message>`")
            else:
                offset, encoded = encrypt(msg)
                teleport_animation(msg, offset, encoded)
                add_message(
                    "assistant",
                    f"🧬 Offset: `{offset}`\n🔒 Encrypted: `{encoded}`"
                )

        elif user_input.startswith("/decrypt"):
            try:
                _, offset_str, encoded = user_input.split(" ", 2)
                offset = int(offset_str)
                decoded = decrypt(encoded, offset)
                add_message("assistant", f"🔓 Decrypted: `{decoded}`")
            except Exception as e:
                add_message("assistant", f"Error: {e}")

        else:
            add_message("assistant", "Unknown command. Type `/help`.")

        st.rerun()

    except Exception as e:
        tb = traceback.format_exc()
        add_message("assistant", f"⚠️ Error:\n```\n{tb}\n```")
        st.rerun()

