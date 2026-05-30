import random
import time
import streamlit as st

MOVES = {"Rock": "🪨", "Paper": "📄", "Scissors": "✂️"}
WINS_AGAINST = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}
BEATS_MSG = {
    "Rock": "Rock crushes Scissors",
    "Paper": "Paper covers Rock",
    "Scissors": "Scissors cut Paper",
}

st.set_page_config(page_title="Rock Paper Scissors", page_icon="✂️", layout="centered")

st.markdown("""
<style>
.arena-card {
    text-align: center;
    padding: 24px 12px;
    border-radius: 16px;
    background: #1e1e2e;
    color: white;
    min-height: 160px;
}
.arena-label {
    margin: 0 0 4px 0;
    font-size: 13px;
    opacity: 0.6;
    text-transform: uppercase;
    letter-spacing: 2px;
}
.arena-emoji { font-size: 72px; margin: 8px 0; line-height: 1; }
.arena-name  { font-size: 16px; font-weight: bold; margin: 0; }
.vs-block    { text-align: center; padding-top: 48px; font-size: 28px; font-weight: 900; opacity: 0.5; }
.countdown   { text-align: center; padding-top: 36px; font-size: 64px; line-height: 1; }
.streak-win  { color: #ff6b35; font-weight: bold; font-size: 18px; }
.streak-loss { color: #a0a0a0; font-weight: bold; font-size: 18px; }
</style>
""", unsafe_allow_html=True)


def arena_card(label, emoji, name=""):
    return f"""
    <div class="arena-card">
        <p class="arena-label">{label}</p>
        <p class="arena-emoji">{emoji}</p>
        <p class="arena-name">{name}</p>
    </div>
    """


def get_result(player: str, computer: str) -> str:
    if player == computer:
        return "tie"
    return "win" if WINS_AGAINST[player] == computer else "loss"


def init_state():
    defaults = {
        "wins": 0, "losses": 0, "ties": 0,
        "streak": 0,
        "history": [],
        "player_choice": None, "computer_choice": None, "result": None,
        "phase": "pick",
        "countdown_n": 1,
        "pending_choice": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def play(player_choice: str):
    computer_choice = random.choice(list(MOVES.keys()))
    result = get_result(player_choice, computer_choice)
    st.session_state.player_choice = player_choice
    st.session_state.computer_choice = computer_choice
    st.session_state.result = result
    if result == "win":
        st.session_state.wins += 1
        st.session_state.streak = max(st.session_state.streak, 0) + 1
    elif result == "loss":
        st.session_state.losses += 1
        st.session_state.streak = min(st.session_state.streak, 0) - 1
    else:
        st.session_state.ties += 1
        st.session_state.streak = 0
    st.session_state.history.insert(0, {
        "player": player_choice,
        "computer": computer_choice,
        "result": result,
    })
    st.session_state.history = st.session_state.history[:5]


def reset():
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def move_buttons(key_prefix: str):
    cols = st.columns(3)
    for i, (move, emoji) in enumerate(MOVES.items()):
        with cols[i]:
            if st.button(f"{emoji}  {move}", use_container_width=True, key=f"{key_prefix}_{move}"):
                st.session_state.phase = "countdown"
                st.session_state.countdown_n = 1
                st.session_state.pending_choice = move
                st.rerun()


init_state()

st.title("Rock · Paper · Scissors")
st.markdown("")

# ── Phase: countdown ──────────────────────────────────────────────────────────
if st.session_state.phase == "countdown":
    n = st.session_state.countdown_n
    player_emoji = MOVES[st.session_state.pending_choice]
    cycling_emoji = MOVES[random.choice(list(MOVES.keys()))]

    col_l, col_c, col_r = st.columns([5, 3, 5])
    with col_l:
        st.markdown(arena_card("You", player_emoji, st.session_state.pending_choice), unsafe_allow_html=True)
    with col_c:
        labels = {1: "1️⃣", 2: "2️⃣", 3: "3️⃣"}
        st.markdown(f'<div class="countdown">{labels[n]}</div>', unsafe_allow_html=True)
    with col_r:
        st.markdown(arena_card("Computer", cycling_emoji, "thinking…"), unsafe_allow_html=True)

    time.sleep(0.25)

    if n < 3:
        st.session_state.countdown_n += 1
        st.rerun()
    else:
        play(st.session_state.pending_choice)
        st.session_state.phase = "result"
        st.rerun()

# ── Phase: result ─────────────────────────────────────────────────────────────
elif st.session_state.phase == "result":
    result = st.session_state.result
    p_choice = st.session_state.player_choice
    c_choice = st.session_state.computer_choice

    result_icon = {"win": "🏆", "loss": "💀", "tie": "🤝"}[result]

    col_l, col_c, col_r = st.columns([5, 3, 5])
    with col_l:
        st.markdown(arena_card("You", MOVES[p_choice], p_choice), unsafe_allow_html=True)
    with col_c:
        st.markdown(f'<div class="countdown">{result_icon}</div>', unsafe_allow_html=True)
    with col_r:
        st.markdown(arena_card("Computer", MOVES[c_choice], c_choice), unsafe_allow_html=True)

    st.markdown("")
    if result == "win":
        st.success(f"You win! {BEATS_MSG[p_choice]} 🎉")
    elif result == "loss":
        st.error(f"Computer wins! {BEATS_MSG[c_choice]} 😞")
    else:
        st.info(f"It's a tie! You both chose {p_choice} 🤝")

    st.markdown("**Play again:**")
    move_buttons("result")

# ── Phase: pick ───────────────────────────────────────────────────────────────
else:
    col_l, col_c, col_r = st.columns([5, 3, 5])
    with col_l:
        st.markdown(arena_card("You", "❓", ""), unsafe_allow_html=True)
    with col_c:
        st.markdown('<div class="vs-block">VS</div>', unsafe_allow_html=True)
    with col_r:
        st.markdown(arena_card("Computer", "❓", ""), unsafe_allow_html=True)

    st.markdown("")
    st.markdown("**Choose your move:**")
    move_buttons("pick")

# ── Score & history ───────────────────────────────────────────────────────────
st.divider()

streak = st.session_state.streak
if streak >= 2:
    st.markdown(f'<p class="streak-win">🔥 {streak}-win streak!</p>', unsafe_allow_html=True)
elif streak <= -2:
    st.markdown(f'<p class="streak-loss">💀 {abs(streak)}-loss streak</p>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
c1.metric("Wins", st.session_state.wins)
c2.metric("Losses", st.session_state.losses)
c3.metric("Ties", st.session_state.ties)

if st.session_state.history:
    st.markdown("**Last rounds**")
    icons = {"win": "✅", "loss": "❌", "tie": "➖"}
    for h in st.session_state.history:
        st.markdown(
            f"{icons[h['result']]} {MOVES[h['player']]} **{h['player']}** "
            f"vs {MOVES[h['computer']]} **{h['computer']}**"
        )

st.button("Reset", on_click=reset)
