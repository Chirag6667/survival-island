import json
from pathlib import Path
import streamlit as st
import pandas as pd

st.title("Survival Island")

# rglob also finds logs in your subfolders
files = sorted(Path("logs").rglob("*.json"), key=lambda f: f.name, reverse=True)
if not files:
    st.warning("No saved games yet. Run game.py first.")
    st.stop()

# newest game is selected first
file = st.selectbox("Game", files)
log = json.loads(file.read_text())

days = sorted({turn["day"] for turn in log})
day = st.radio("Day", days, horizontal=True)
today = [turn for turn in log if turn["day"] == day]
# show the ending only on the last day, to avoid spoilers
if day == days[-1]:
    ending = file.with_suffix(".txt")
    if ending.exists():
        st.success(ending.read_text())
    else:
        st.info("No saved result for this game.")

# the last turn holds the latest state of the world
state = today[-1]["world"]

# one column per agent
for col, (name, a) in zip(st.columns(3), state["agents"].items()):
    with col:
        st.subheader(name if a["health"] > 0 else f"{name} 💀")
        # progress bars only accept 0 to 100
        st.progress(max(0, min(100, a["health"])), text=f"Health {a['health']}")
        st.write("🍎" * a["food"] or "No food")

st.subheader("What happened")
for turn in today:
    with st.chat_message(turn["name"]):
        st.write(f"**{turn['result']}**")
        # the model's own explanation, in small text
        st.caption(turn["decision"]["reason"])

names = list(state["agents"])
# rows = who is trusting, columns = whom they trust
table = pd.DataFrame.from_dict(state["trust"], orient="index").reindex(index=names, columns=names)
# whole numbers, and a dash where an agent meets itself
st.table(table.map(lambda x: "-" if pd.isna(x) else f"{x:.0f}"))