import streamlit as st
import pandas as pd
import random

# -------------------------
# 기본 설정
# -------------------------
st.set_page_config(
    page_title="🎬 음악 · 영화 데이터 해석 퀴즈",
    page_icon="🎬",
    layout="centered"
)

# -------------------------
# 첫 화면: 학번 / 이름
# -------------------------
st.title("🎬 음악 · 영화 데이터 해석 퀴즈")
st.markdown("가상의 표와 그래프를 보고 데이터를 해석하는 퀴즈입니다.")
st.markdown("**학번:** 2023204064  |  **이름:** 김경민")
st.divider()

# -------------------------
# 세션 상태 초기화
# -------------------------
defaults = {
    "logged_in": False,
    "signup_mode": False,
    "show_result": False,
    "score": 0,
    "quiz_pack": None,
    "last_pack_idx": None,
    "users": {"2023204064": "1234"}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# -------------------------
# 유틸 함수
# -------------------------
def clear_answer_keys():
    """문제 선택값 초기화"""
    for key in ["q1", "q2", "q3", "q4", "q5"]:
        if key in st.session_state:
            del st.session_state[key]


def reset_quiz_state():
    """결과/점수/선택값 초기화"""
    st.session_state.show_result = False
    st.session_state.score = 0
    clear_answer_keys()


def format_dataframe_with_commas(df: pd.DataFrame):
    """숫자 컬럼에 쉼표를 넣어 보기 좋게 표시"""
    numeric_cols = df.select_dtypes(include="number").columns
    format_dict = {col: "{:,}" for col in numeric_cols}
    return df.style.format(format_dict)


# -------------------------
# 캐싱: 퀴즈 세트 데이터
# 정적인 데이터이므로 캐싱하여 반복 생성 방지
# -------------------------
@st.cache_data
def load_quiz_packs():
    return [
        {
            "title": "세트 A · 영화 장르 선호도 & 음악 장르 스트리밍",
            "graph_title": "영화 장르 선호도 조사",
            "graph_df": pd.DataFrame({
                "영화 장르": ["액션", "SF", "드라마", "코미디"],
                "선호 학생 수(명)": [130, 110, 95, 65]
            }),
            "table_title": "음악 장르별 월간 스트리밍 수",
            "table_df": pd.DataFrame({
                "음악 장르": ["팝", "발라드", "힙합", "OST"],
                "월간 스트리밍 수(회)": [1_800_000, 1_500_000, 1_200_000, 900_000]
            }),
            "questions": [
                {
                    "question": "위 그래프를 기준으로 가장 선호도가 높은 영화 장르는 무엇인가?",
                    "options": ["액션", "SF", "드라마", "코미디"],
                    "answer": "액션",
                    "explanation": "액션 장르가 130명으로 가장 높습니다."
                },
                {
                    "question": "액션과 코미디의 선호 학생 수 차이는 얼마인가?",
                    "options": ["45명", "55명", "65명", "75명"],
                    "answer": "65명",
                    "explanation": "액션 130명 - 코미디 65명 = 65명입니다."
                },
                {
                    "question": "표를 기준으로 가장 많이 스트리밍된 음악 장르는 무엇인가?",
                    "options": ["팝", "발라드", "힙합", "OST"],
                    "answer": "팝",
                    "explanation": "팝이 1,800,000회로 가장 높습니다."
                },
                {
                    "question": "발라드와 OST의 월간 스트리밍 수를 합하면 얼마인가?",
                    "options": ["2,100,000회", "2,200,000회", "2,400,000회", "2,700,000회"],
                    "answer": "2,400,000회",
                    "explanation": "발라드 1,500,000회 + OST 900,000회 = 2,400,000회입니다."
                },
                {
                    "question": "그래프와 표를 함께 봤을 때 가장 타당한 해석은 무엇인가?",
                    "options": [
                        "영화는 코미디가 가장 인기 있고, 음악은 OST가 가장 많이 재생된다.",
                        "영화는 액션 선호가 가장 높고, 음악은 팝 재생 수가 가장 많다.",
                        "영화와 음악 모두 모든 항목의 수치가 거의 동일하다.",
                        "영화는 드라마 중심이고, 음악은 힙합 중심이라고 볼 수 있다."
                    ],
                    "answer": "영화는 액션 선호가 가장 높고, 음악은 팝 재생 수가 가장 많다.",
                    "explanation": "그래프에서는 액션, 표에서는 팝이 각각 가장 높은 수치입니다."
                }
            ]
        },
        {
            "title": "세트 B · OTT 시청 수 & 콘서트 티켓 판매량",
            "graph_title": "OTT 플랫폼별 월간 영화 시청 수",
            "graph_df": pd.DataFrame({
                "OTT 플랫폼": ["넷플릭스", "티빙", "웨이브", "디즈니+"],
                "월간 영화 시청 수(회)": [220_000, 180_000, 160_000, 140_000]
            }),
            "table_title": "가수별 콘서트 티켓 판매량",
            "table_df": pd.DataFrame({
                "가수": ["아티스트 A", "아티스트 B", "아티스트 C", "아티스트 D"],
                "티켓 판매량(장)": [9_500, 8_700, 10_300, 7_600]
            }),
            "questions": [
                {
                    "question": "그래프에서 가장 많은 시청 수를 기록한 플랫폼은 무엇인가?",
                    "options": ["넷플릭스", "티빙", "웨이브", "디즈니+"],
                    "answer": "넷플릭스",
                    "explanation": "넷플릭스가 220,000회로 가장 높습니다."
                },
                {
                    "question": "티빙과 디즈니+의 월간 영화 시청 수 차이는 얼마인가?",
                    "options": ["20,000회", "30,000회", "40,000회", "50,000회"],
                    "answer": "40,000회",
                    "explanation": "티빙 180,000회 - 디즈니+ 140,000회 = 40,000회입니다."
                },
                {
                    "question": "표에서 가장 많은 티켓을 판매한 가수는 누구인가?",
                    "options": ["아티스트 A", "아티스트 B", "아티스트 C", "아티스트 D"],
                    "answer": "아티스트 C",
                    "explanation": "아티스트 C가 10,300장으로 가장 높습니다."
                },
                {
                    "question": "아티스트 A와 아티스트 B의 티켓 판매량 합계는 얼마인가?",
                    "options": ["16,200장", "17,200장", "18,200장", "19,200장"],
                    "answer": "18,200장",
                    "explanation": "9,500장 + 8,700장 = 18,200장입니다."
                },
                {
                    "question": "그래프와 표를 함께 고려했을 때 가장 타당한 해석은 무엇인가?",
                    "options": [
                        "디즈니+가 가장 인기 있는 플랫폼이고, 아티스트 D가 가장 많은 티켓을 팔았다.",
                        "넷플릭스의 시청 수가 가장 높고, 아티스트 C의 티켓 판매량이 가장 많다.",
                        "OTT 플랫폼 수치와 티켓 판매량은 모두 거의 동일하다.",
                        "웨이브가 1위이고, 아티스트 B가 가장 높은 판매량을 기록했다."
                    ],
                    "answer": "넷플릭스의 시청 수가 가장 높고, 아티스트 C의 티켓 판매량이 가장 많다.",
                    "explanation": "그래프 1위는 넷플릭스, 표 1위는 아티스트 C입니다."
                }
            ]
        },
        {
            "title": "세트 C · 분기별 독립영화 관객 수 & OST 다운로드 수",
            "graph_title": "분기별 독립영화 관객 수",
            "graph_df": pd.DataFrame({
                "분기": ["1분기", "2분기", "3분기", "4분기"],
                "관객 수(명)": [48_000, 62_000, 75_000, 55_000]
            }),
            "table_title": "영화 OST별 다운로드 수",
            "table_df": pd.DataFrame({
                "OST": ["OST A", "OST B", "OST C", "OST D"],
                "다운로드 수(건)": [320_000, 280_000, 410_000, 300_000]
            }),
            "questions": [
                {
                    "question": "그래프를 기준으로 관객 수가 가장 많은 분기는 언제인가?",
                    "options": ["1분기", "2분기", "3분기", "4분기"],
                    "answer": "3분기",
                    "explanation": "3분기가 75,000명으로 가장 많습니다."
                },
                {
                    "question": "3분기 관객 수는 1분기보다 몇 명 더 많은가?",
                    "options": ["17,000명", "27,000명", "37,000명", "47,000명"],
                    "answer": "27,000명",
                    "explanation": "75,000명 - 48,000명 = 27,000명입니다."
                },
                {
                    "question": "표에서 다운로드 수가 가장 높은 OST는 무엇인가?",
                    "options": ["OST A", "OST B", "OST C", "OST D"],
                    "answer": "OST C",
                    "explanation": "OST C가 410,000건으로 가장 높습니다."
                },
                {
                    "question": "OST A와 OST D의 다운로드 수를 합하면 얼마인가?",
                    "options": ["520,000건", "620,000건", "720,000건", "820,000건"],
                    "answer": "620,000건",
                    "explanation": "320,000건 + 300,000건 = 620,000건입니다."
                },
                {
                    "question": "그래프와 표를 함께 봤을 때 가장 타당한 해석은 무엇인가?",
                    "options": [
                        "1분기가 가장 높은 관객 수를 보였고, OST B가 가장 많이 다운로드되었다.",
                        "3분기에 독립영화 관심이 가장 높았고, OST C의 다운로드 수가 가장 많았다.",
                        "모든 분기의 관객 수와 모든 OST의 다운로드 수는 동일하다.",
                        "4분기에 관객 수가 가장 많고, OST D가 가장 인기가 많았다."
                    ],
                    "answer": "3분기에 독립영화 관심이 가장 높았고, OST C의 다운로드 수가 가장 많았다.",
                    "explanation": "그래프 최고는 3분기, 표 최고는 OST C입니다."
                }
            ]
        }
    ]


def select_new_quiz_pack():
    """직전 세트와 다른 세트를 선택"""
    packs = load_quiz_packs()
    available_indices = list(range(len(packs)))

    if st.session_state.last_pack_idx in available_indices and len(available_indices) > 1:
        available_indices.remove(st.session_state.last_pack_idx)

    new_idx = random.choice(available_indices)
    st.session_state.quiz_pack = packs[new_idx]
    st.session_state.last_pack_idx = new_idx


def render_question(q_number, q_data, key_name):
    st.markdown(f"**Q{q_number}. {q_data['question']}**")
    return st.radio(
        label=f"{key_name}_label",
        options=q_data["options"],
        key=key_name,
        index=None,
        label_visibility="collapsed"
    )


# -------------------------
# 로그인 / 회원가입 화면
# -------------------------
if not st.session_state.logged_in:

    if not st.session_state.signup_mode:
        st.subheader("🔐 로그인")

        user_id = st.text_input("아이디 (학번)")
        user_pw = st.text_input("비밀번호", type="password")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("로그인", use_container_width=True):
                users = st.session_state.users

                if user_id not in users:
                    st.error("❌ 존재하지 않는 아이디입니다.")
                elif users[user_id] != user_pw:
                    st.error("❌ 비밀번호가 틀렸습니다.")
                else:
                    reset_quiz_state()
                    st.session_state.logged_in = True
                    select_new_quiz_pack()
                    st.success("✅ 로그인 성공!")
                    st.rerun()

        with col2:
            if st.button("회원가입", use_container_width=True):
                st.session_state.signup_mode = True
                st.rerun()

    else:
        st.subheader("📝 회원가입")

        new_id = st.text_input("새 아이디 (학번)")
        new_pw = st.text_input("새 비밀번호", type="password")
        new_pw_confirm = st.text_input("비밀번호 확인", type="password")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("가입하기", use_container_width=True):
                if not new_id or not new_pw:
                    st.warning("⚠️ 아이디와 비밀번호를 입력하세요.")
                elif new_pw != new_pw_confirm:
                    st.error("❌ 비밀번호가 일치하지 않습니다.")
                elif new_id in st.session_state.users:
                    st.error("❌ 이미 존재하는 아이디입니다.")
                else:
                    st.session_state.users[new_id] = new_pw
                    st.success("✅ 회원가입 완료! 로그인해주세요.")
                    st.session_state.signup_mode = False
                    st.rerun()

        with col2:
            if st.button("취소", use_container_width=True):
                st.session_state.signup_mode = False
                st.rerun()


# -------------------------
# 퀴즈 화면
# -------------------------
else:
    if st.session_state.quiz_pack is None:
        select_new_quiz_pack()

    pack = st.session_state.quiz_pack
    questions = pack["questions"]

    st.subheader("📊 표 · 그래프 해석형 퀴즈")
    st.markdown(f"**현재 문제 세트:** {pack['title']}")
    st.info("총 5문제입니다. 그래프 2문제, 표 2문제, 종합 문제 1문제로 구성됩니다.")

    # ===== 그래프 영역 =====
    st.markdown(f"### {pack['graph_title']}")
    st.bar_chart(pack["graph_df"].set_index(pack["graph_df"].columns[0]))
    st.dataframe(format_dataframe_with_commas(pack["graph_df"]), use_container_width=True)

    answer1 = render_question(1, questions[0], "q1")
    answer2 = render_question(2, questions[1], "q2")

    # ===== 표 영역 =====
    st.divider()
    st.markdown(f"### {pack['table_title']}")
    st.dataframe(format_dataframe_with_commas(pack["table_df"]), use_container_width=True)

    answer3 = render_question(3, questions[2], "q3")
    answer4 = render_question(4, questions[3], "q4")

    # ===== 종합 문제 =====
    st.divider()
    st.markdown("### 🧠 종합 해석 문제")
    answer5 = render_question(5, questions[4], "q5")

    answers = [answer1, answer2, answer3, answer4, answer5]

    st.divider()

    # 결과 토글
    if st.button("✅ 결과 확인 / 닫기", use_container_width=True):
        if st.session_state.show_result:
            st.session_state.show_result = False
            st.rerun()
        else:
            if any(answer is None for answer in answers):
                st.warning("⚠️ 모든 문제에 답한 후 결과를 확인하세요.")
            else:
                st.session_state.score = sum(
                    user_answer == q["answer"]
                    for user_answer, q in zip(answers, questions)
                )
                st.session_state.show_result = True
                st.rerun()

    # 결과 창
    if st.session_state.show_result:
        st.divider()
        score = st.session_state.score
        total = len(questions)

        st.subheader("📊 퀴즈 결과")
        st.write(f"점수: **{score} / {total}**")

        if score == total:
            st.success("🏆 완벽합니다! 데이터 해석 능력이 아주 뛰어나요.")
        elif score >= 4:
            st.success("🥈 훌륭해요! 대부분의 데이터를 정확하게 해석했어요.")
        elif score >= 3:
            st.info("🙂 괜찮아요! 핵심 흐름은 잘 읽었어요.")
        elif score >= 1:
            st.warning("📘 조금 더 차트를 읽는 연습을 해보면 좋아요.")
        else:
            st.error("😅 다시 도전해보세요! 데이터 해석은 연습할수록 늘어요.")

        st.markdown("#### 📋 정답 및 해설")
        for i, (user_answer, q) in enumerate(zip(answers, questions), start=1):
            is_correct = user_answer == q["answer"]
            icon = "✅" if is_correct else "❌"

            st.markdown(
                f"""
{icon} **Q{i}. {q['question']}**

- 내 답: `{user_answer}`
- 정답: `{q['answer']}`
- 해설: {q['explanation']}
"""
            )

    # 로그아웃
    st.divider()
    if st.button("🔓 로그아웃", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.signup_mode = False
        st.session_state.quiz_pack = None
        reset_quiz_state() # 결과창, 점수, 선택한 답안 로그아웃시에 초기화
        st.rerun()