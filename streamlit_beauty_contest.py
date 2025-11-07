# -*- coding: utf-8 -*-
"""
Created on Fri Nov  7 14:19:52 2025

@author: LENEVO X250
"""

import streamlit as st
import hashlib
import requests
import pandas as pd

API_URL = "https://script.google.com/macros/s/AKfycbyNZNOE1DYNbd4GbGTISJsGrnJ4PYCuip0yjSw3Lr8KkD6-kadKI9mfpKNfiAHEWb0Osw/exec"

def compute_commit_hash(uniid, number, nonce):
    s = f"{uniid}{number}{nonce}"
    return hashlib.sha256(s.encode()).hexdigest()

def commit(uniid, number, nonce):
    commit_hash = compute_commit_hash(uniid, number, nonce)
    resp = requests.post(API_URL, data={"kind": "commit", "uniid": uniid, "commit": commit_hash})
    return commit_hash, resp.text

def reveal(uniid, number, nonce):
    resp = requests.post(API_URL, data={"kind": "reveal", "uniid": uniid, "number": number, "nonce": nonce})
    return resp.text

def get_commits():
    return pd.read_csv(API_URL+"?table=commits")

def get_reveals():
    return pd.read_csv(API_URL+"?table=reveals")

def fancy_header():
    st.markdown(
        """
        <style>
        .main { background-color: #f7fafc;}
        .stButton>button {background-color: #4B9CD3; color: white; border-radius:20px;}
        .stTextInput>div>input {border:2px solid #4B9CD3;}
        .block-container {padding:2rem;}
        </style>
        """, unsafe_allow_html=True)
    st.image("https://images.unsplash.com/photo-1506744038136-46273834b3fb", use_column_width=True)
    st.title("💎 Decentralized Beauty Contest")
    st.markdown("#### Game theory meets blockchain—Professional, Chic & Trustless! 🕶️")

# Streamlit layout
fancy_header()
tab1, tab2, tab3 = st.tabs(["Commit", "Reveal", "Leaderboard"])

with tab1:
    st.header("Commit Your Guess (Pre-deadline)")
    uniid = st.text_input("University ID")
    number = st.slider("Your Guess (0-100)", 0, 100, 50)
    nonce = st.text_input("Secret Nonce (keep private!)", type="password")
    if st.button("Submit Commit"):
        if uniid and nonce:
            commit_hash, resp = commit(uniid, number, nonce)
            st.success(f"Commit successful! Your hash:\n `{commit_hash}`")
            st.info("Save your nonce and uniid for the reveal phase.")
        else:
            st.error("All fields required!")

with tab2:
    st.header("Reveal Your Guess (Post-deadline)")
    uniid_r = st.text_input("University ID (Reveal)")
    number_r = st.number_input("Your Guess (Reveal)", min_value=0, max_value=100, step=1)
    nonce_r = st.text_input("Secret Nonce (Reveal)", type="password")
    if st.button("Reveal"):
        resp = reveal(uniid_r, number_r, nonce_r)
        st.success(f"Reveal submitted! {resp}")
        st.info("Your guess and nonce have been matched with your commit if valid.")

with tab3:
    st.header("Leaderboard")
    st.markdown("Closest guesses to **target average win!** Check transparency below.")
    try:
        reveals = get_reveals()
        if not reveals.empty:
            avg = reveals['number'].mean()
            target = 0.67 * avg
            reveals['distance'] = (reveals['number'] - target).abs()
            winners = reveals.sort_values('distance').head(3)
            st.metric("Class Average", f"{avg:.2f}")
            st.metric("Target (67% of avg)", f"{target:.2f}")
            st.table(winners[['uniid', 'number', 'nonce', 'distance']].rename(columns={'uniid': 'ID', 'number': 'Guess', 'nonce': 'Nonce', 'distance': 'Dist to Target'}))
        else:
            st.info("Leaderboard will show after reveals.")
    except Exception:
        st.warning("Leaderboard not released yet or API not accessible.")

st.markdown("Powered by Streamlit ✨ | Blockchain trust | Keynesian beauty contest theory | NEOMA Fintech")

