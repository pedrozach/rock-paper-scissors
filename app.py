import random
import streamlit as st

MOVES = {"Rock": "🪨", "Paper": "📄", "Scissors": "✂️"}

WINS_AGAINST = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}


def get_result(player: str, computer: str) -> str:
    if player == computer:
        return "tie"
    if WINS_AGAINST[player] == computer:
        return "win"
    return "loss"


def init_state():
    for key, default in [("wins", 0), ("losses", 0), ("ties", 0),
                         ("player_choice", None), ("computer_choice", None),
                         ("result", None)]:
        if key not in st.session_state:
            st.session_state[key] = default


def play(player_choice: str):
    computer_choice = random.choice(list(MOVES.keys()))
    result = get_result(player_choice, computer_choice)
    st.session_state.player_choice = player_choice
    st.session_state.computer_choice = computer_choice
    st.session_state.result = result
    if result == "win":
        st.session_state.wins += 1
    elif result == "loss":
        st.session_state.losses += 1
    else:
        st.session_state.ties += 1


def reset():
    for key in ("wins", "losses", "ties", "player_choice", "computer_choice", "result"):
        del st.session_state[key]


init_state()

st.title("Rock, Paper, Scissors")

left, right = st.columns(2)

with left:
    st.subheader("Your move")
    for move, emoji in MOVES.items():
        if st.button(f"{emoji} {move}", use_container_width=True):
            play(move)

with right:
    st.subheader("Computer's move")
    if st.session_state.computer_choice:
        choice = st.session_state.computer_choice
        st.markdown(f"## {MOVES[choice]} {choice}")

if st.session_state.result:
    result = st.session_state.result
    if result == "win":
        st.success("You win! 🎉")
    elif result == "loss":
        st.error("Computer wins! 😞")
    else:
        st.info("It's a tie! 🤝")

st.divider()

st.subheader("Score")
c1, c2, c3 = st.columns(3)
c1.metric("Wins", st.session_state.wins)
c2.metric("Losses", st.session_state.losses)
c3.metric("Ties", st.session_state.ties)

st.button("Reset", on_click=reset)
