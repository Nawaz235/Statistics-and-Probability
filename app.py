import html
import os
import random
import re
from collections import Counter

import streamlit as st
from groq import Groq

MODEL = "openai/gpt-oss-120b"
REFUSAL = "My dear Candidate this subject does not belong to you in this semester"

st.set_page_config(page_title="Statistics for English", page_icon="📊", layout="centered")

# ---------- Look: graph paper, histogram and bell curve ----------
BARS = "".join(
    f'<rect x="{20 + i * 34}" y="{100 - h}" width="30" height="{h}" fill="#F4B942" opacity=".85"/>'
    for i, h in enumerate([12, 26, 48, 74, 88, 74, 48, 26, 12]))
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@700&family=Source+Sans+3:wght@400;600&display=swap');
.stApp {{color:#231B3A; font-family:'Source Sans 3',sans-serif; background-color:#FAF9FD;
  background-image:linear-gradient(#E9E5F4 1px, transparent 1px),linear-gradient(90deg,#E9E5F4 1px, transparent 1px);
  background-size:26px 26px;}}
.stApp p, .stApp li, .stApp label {{color:#231B3A;}}
h1,h2,h3 {{font-family:'Fraunces',serif; color:#3B2171;}}
.hero {{background:#3B2171; border-radius:16px; padding:24px; margin-bottom:18px;}}
.hero h1 {{color:#fff; margin:0;}} .hero p {{color:#E4DBFA !important; margin:6px 0;}}
.hero svg {{width:100%; max-width:340px;}}
.greet {{background:#FFF0C9; border-left:8px solid #D98E04; border-radius:10px; padding:14px 18px; font-size:1.15rem;}}
[data-testid="stExpander"] {{background:#fff; border-radius:10px;}}
.stButton button, .stFormSubmitButton button {{background:#0F766E; border:0; border-radius:10px;}}
.stButton button p, .stFormSubmitButton button p {{color:#fff; font-weight:600;}}
.katex-display {{overflow-x:auto; overflow-y:hidden; padding:6px 0;}}
</style>
<div class="hero"><h1>Statistics for English</h1>
<p>Language and literature students, batches 2K24 and 2K26</p>
<svg viewBox="0 0 340 110">{BARS}<path d="M5 98 C90 98 110 8 171 8 S250 98 337 98" fill="none" stroke="#fff" stroke-width="3"/></svg></div>
""", unsafe_allow_html=True)

# ---------- Topics. Add a new day's topic here as: "Name": ("definition", "example"), ----------
TOPICS = {
    "Statistics: definition": (
        "Statistics is the science of **collecting, organising, presenting, analysing and interpreting** data to reach conclusions.",
        "A teacher collects the marks of a class, arranges them and finds how well the class did."),
    "Population": (
        "A population is the **whole group** of people or things we want to study.",
        "All the students of an English department."),
    "Sample": (
        "A sample is a **small part** of the population, chosen to represent the whole.",
        "50 students selected from all the students of the English department."),
    "Measurement scales": (
        "- **Nominal:** names or categories with no order.\n- **Ordinal:** categories with an order, but the gaps are not equal.\n"
        "- **Interval:** equal gaps, but no true zero.\n- **Ratio:** equal gaps and a true zero.",
        "Nominal: genre of a book. Ordinal: 1st, 2nd, 3rd position. Interval: temperature in °C. Ratio: number of pages."),
    "Descriptive and inferential statistics": (
        "**Descriptive statistics** summarises the data we have. **Inferential statistics** uses a sample to draw a conclusion about the population.",
        "Descriptive: the average mark of your class is 68. Inferential: using that sample to estimate the average of the whole department."),
    "Central tendency: Mean": (
        "Central tendency is a single value that represents the centre of the data. The **simple mean** is the total of the values divided by how many there are.",
        r"$$\bar{x}=\frac{\sum x}{n}$$"),
    "Central tendency: Median": (
        "The **median** is the middle value after arranging the data in order.",
        "If $n$ is odd, take the middle value. If $n$ is even, take the average of the two middle values."),
    "Central tendency: Mode": (
        "The **mode** is the value that occurs most often.",
        "Data can have one mode, more than one mode, or no mode when every value occurs equally often."),
}

CONTEXTS = ["marks in a poetry quiz", "novels read by students", "poems studied each week",
            "new words learnt each day", "words in some sentences", "marks in a grammar test",
            "pages read each evening", "essays written by students", "minutes spent reading",
            "characters in some short stories"]


# ---------- Mean, median and mode: computed by Python, so answers are exact ----------
def make_data(kind, seed):
    r = random.Random(seed)
    sets = []
    for i in range(20):
        n = r.choice([5, 6, 7, 8])
        data = [r.randint(2, 20) for _ in range(n)]
        if kind == "Mean":
            data[-1] += (-sum(data)) % n          # keeps the mean a whole number
        if kind == "Mode":
            data = r.sample(range(2, 21), n)      # all different: no mode
            if i % 5:
                data[1] = data[0]
                if i % 5 == 4:
                    data[3] = data[2]             # two modes
                r.shuffle(data)
        sets.append((CONTEXTS[i % 10], data))
    return sets


def nums(values):
    return ",\\; ".join(f"{v:g}" for v in values)


def solve(kind, data):
    n = len(data)
    if kind == "Mean":
        total = sum(data)
        st.markdown("**Step 1:** add all the values.")
        st.latex(r"\sum x = " + " + ".join(map(str, data)) + f" = {total}")
        st.markdown(f"**Step 2:** count the values: $n = {n}$.")
        st.markdown("**Step 3:** divide the total by the count.")
        st.latex(rf"\bar{{x}} = \frac{{\sum x}}{{n}} = \frac{{{total}}}{{{n}}} = \boxed{{{total / n:g}}}")
    elif kind == "Median":
        s = sorted(data)
        st.markdown("**Step 1:** arrange the values from smallest to largest.")
        st.latex(nums(s))
        st.markdown(f"**Step 2:** count the values: $n = {n}$, which is {'odd' if n % 2 else 'even'}.")
        st.markdown("**Step 3:** find the middle.")
        if n % 2:
            st.latex(rf"\text{{Median}} = \left(\frac{{n+1}}{{2}}\right)\text{{th value}} = \boxed{{{s[n // 2]}}}")
        else:
            a, b = s[n // 2 - 1], s[n // 2]
            st.latex(rf"\text{{Median}} = \frac{{{a} + {b}}}{{2}} = \boxed{{{(a + b) / 2:g}}}")
    else:
        st.markdown("**Step 1:** arrange the values.")
        st.latex(nums(sorted(data)))
        counts = Counter(data)
        top = max(counts.values())
        st.markdown("**Step 2:** count how often each value occurs.")
        if top == 1:
            st.markdown("**Step 3:** every value occurs once, so there is **no mode**.")
        else:
            modes = sorted(v for v, c in counts.items() if c == top)
            st.markdown(f"**Step 3:** the highest frequency is {top}.")
            st.latex(rf"\text{{Mode}} = \boxed{{{nums(modes)}}}")


def question(number, context, data):
    st.markdown(f"**{number}.** These are {context}:")
    st.latex(nums(data))


# ---------- Groq: examples for the theory topics ----------
def get_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY")


def fix_math(text):
    text = re.sub(r"\\\[(.*?)\\\]", lambda m: f"\n\n$$\n{m.group(1).strip()}\n$$\n\n", text, flags=re.S)
    return re.sub(r"\\\((.*?)\\\)", lambda m: f"${m.group(1).strip()}$", text, flags=re.S)


@st.cache_data(show_spinner="Preparing your examples...")
def ask_groq(topic, definition, roll):
    prompt = (
        f"You teach statistics to English literature students. Topic: {topic}. Definition used: {definition} "
        "Stay strictly inside this topic. Use very easy English and examples from language, books and classrooms. "
        "Write 10 short solved examples, each headed '### Example n' with numbered steps and a final answer. "
        "Then a line with only ===PRACTICE===, then 10 numbered practice problems without answers. "
        "Then a line with only ===ANSWERS===, then the 10 short answers. "
        f"Make the examples different for student {roll}. Write any mathematics in LaTeX with $ or $$ only. "
        "No tables or code blocks.")
    res = Groq(api_key=get_key()).chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": prompt}],
        reasoning_effort="low", max_completion_tokens=5000)
    return fix_math(res.choices[0].message.content)


# ---------- Login ----------
with st.form("login"):
    roll_in = st.text_input("Roll number", placeholder="2K24-ENGUK-1 or 2K26-ENGUK-1")
    if st.form_submit_button("Enter class"):
        st.session_state.roll = roll_in.strip().upper()

if "roll" not in st.session_state:
    st.stop()
roll = st.session_state.roll
if not re.fullmatch(r"2K(24|26)-ENGUK-[0-9]+", roll):
    st.error(REFUSAL)
    st.stop()
st.markdown(f'<div class="greet">👋 Welcome, dear candidate <b>{html.escape(roll)}</b>. '
            "Let us make statistics easy, one step at a time.</div>", unsafe_allow_html=True)

# ---------- Lesson ----------
topic = st.selectbox("Choose a topic", list(TOPICS))
definition, example = TOPICS[topic]
learn, solved, practice = st.tabs(["Definition", "10 solved examples", "10 practice problems"])

with learn:
    st.subheader(topic)
    st.info(definition)
    st.markdown("**Simple example**\n\n" + example)

if topic.startswith("Central tendency"):
    kind = topic.split(": ")[1]
    sets = make_data(kind, f"{roll}-{kind}")
    with solved:
        for i, (context, data) in enumerate(sets[:10], 1):
            with st.expander(f"Example {i}", expanded=i == 1):
                question(i, context, data)
                solve(kind, data)
    with practice:
        for i, (context, data) in enumerate(sets[10:], 1):
            question(i, context, data)
            st.markdown(f"Find the **{kind.lower()}**.")
            with st.expander("Check your answer"):
                solve(kind, data)
else:
    key = f"{roll}|{topic}"
    with solved:
        if st.button("Show my examples and practice problems"):
            if not get_key():
                st.error("Groq API key is missing. Add GROQ_API_KEY to .streamlit/secrets.toml.")
            else:
                try:
                    st.session_state[key] = ask_groq(topic, definition, roll)
                except Exception as err:
                    st.error(f"Could not reach Groq. Wait a minute and try again. Details: {err}")
        if key in st.session_state:
            first, _, rest = st.session_state[key].partition("===PRACTICE===")
            st.markdown(first)
            st.caption("AI generated. Confirm doubtful points with your teacher.")
    with practice:
        if key in st.session_state:
            tasks, _, answers = rest.partition("===ANSWERS===")
            st.markdown(tasks)
            if answers.strip():
                with st.expander("Check your answers"):
                    st.markdown(answers)
        else:
            st.write("First press the button in the solved examples tab.")
