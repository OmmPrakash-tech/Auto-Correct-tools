"""
Autocorrect AI Tool — Streamlit Web App
=======================================
Run with:  streamlit run app.py
"""

import streamlit as st
from autocorrect.textblob_corrector import correct_spelling, get_word_suggestions
from autocorrect.utils import highlight_changes, format_change_report

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Autocorrect AI Tool",
    page_icon="✍️",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Sora:wght@400;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Sora', sans-serif; }
    code, pre { font-family: 'JetBrains Mono', monospace; }

    .main-title {
        font-size: 2.6rem; font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #a855f7, #ec4899);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .subtitle { color: #64748b; font-size: 1rem; margin-top: 0.2rem; }

    .result-box {
        background: #f8fafc; border: 1px solid #e2e8f0;
        border-radius: 12px; padding: 1rem 1.25rem;
        font-size: 1.05rem; line-height: 1.7;
        min-height: 60px;
    }
    .change-pill {
        display: inline-block;
        background: #ede9fe; color: #6d28d9;
        border-radius: 999px; padding: 2px 10px;
        font-size: 0.82rem; font-weight: 600;
        margin: 2px 3px;
    }
    .info-card {
        background: #f0fdf4; border-left: 4px solid #22c55e;
        padding: 0.75rem 1rem; border-radius: 0 8px 8px 0;
        margin-top: 0.5rem;
    }
    .warn-card {
        background: #fff7ed; border-left: 4px solid #f97316;
        padding: 0.75rem 1rem; border-radius: 0 8px 8px 0;
        margin-top: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="main-title">✍️ Autocorrect AI Tool</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Spelling correction powered by TextBlob · '
    "Context-aware correction powered by BERT</p>",
    unsafe_allow_html=True,
)
st.divider()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    mode = st.radio(
        "Correction Mode",
        ["TextBlob (Fast)", "BERT (Context-Aware)", "Both (Compare)"],
        index=0,
        help=(
            "TextBlob is fast but context-blind.\n"
            "BERT understands context but is slower."
        ),
    )

    if "BERT" in mode:
        confidence = st.slider(
            "BERT Confidence Threshold",
            min_value=0.05,
            max_value=0.60,
            value=0.15,
            step=0.05,
            help="Lower → more aggressive corrections. Higher → only very confident fixes.",
        )
    else:
        confidence = 0.15

    st.divider()
    st.markdown("**ℹ️ About**")
    st.caption(
        "**TextBlob** uses word-frequency statistics "
        "to fix spelling — fast but no context.\n\n"
        "**BERT** (bert-base-uncased) uses masked language "
        "modelling to predict the most contextually appropriate word — "
        "catches real-word errors like *short* → *shirt*."
    )

# ── Input ─────────────────────────────────────────────────────────────────────
col_in, col_out = st.columns(2, gap="large")

EXAMPLES = [
    "I like your short, it lokks amazeng on you.",
    "She recieved teh paackage yestarday.",
    "The whether is beatiful tooday.",
    "He goed to the store and buyed milk.",
]

with col_in:
    st.subheader("📥 Input Text")
    example_choice = st.selectbox("Load an example →", ["(type your own)"] + EXAMPLES)
    default_text = "" if example_choice == "(type your own)" else example_choice
    user_text = st.text_area(
        "Enter text with spelling / grammar errors:",
        value=default_text,
        height=160,
        placeholder="e.g. I like your short, it lokks amazeng on you.",
        label_visibility="collapsed",
    )
    run_btn = st.button("🔍 Correct Text", type="primary", use_container_width=True)

# ── Processing ─────────────────────────────────────────────────────────────────
if run_btn and user_text.strip():
    with col_out:
        st.subheader("📤 Results")

        # ── TextBlob ─────────────────────────────────────────────────────────
        if mode in ("TextBlob (Fast)", "Both (Compare)"):
            with st.spinner("Running TextBlob correction…"):
                tb_result = correct_spelling(user_text)

            st.markdown("**TextBlob Correction**")
            hl_orig, hl_corr = highlight_changes(
                tb_result["original"], tb_result["corrected"]
            )
            # Always render the FULL corrected sentence (highlighted)
            full_corr_html = tb_result["corrected"]
            # Re-apply inline highlights word-by-word for display
            display_html = hl_corr if hl_corr.strip() else tb_result["corrected"]
            st.markdown(
                f'<div class="result-box">{display_html}</div>',
                unsafe_allow_html=True,
            )
            st.caption(format_change_report(tb_result["changes"], mode="textblob"))

            if tb_result["changes"]:
                st.markdown(
                    "<div class='info-card'>Changes: "
                    + " ".join(
                        f'<span class="change-pill">{o} → {c}</span>'
                        for o, c in tb_result["changes"]
                    )
                    + "</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<div class='warn-card'>⚠️ TextBlob made no corrections. "
                    "Some uncommon misspellings may not be in its dictionary — "
                    "try <b>BERT mode</b> for better coverage.</div>",
                    unsafe_allow_html=True,
                )

            if mode == "Both (Compare)":
                st.divider()

        # ── BERT ─────────────────────────────────────────────────────────────
        if mode in ("BERT (Context-Aware)", "Both (Compare)"):
            with st.spinner("Loading BERT model and running correction… (first run may take ~30s)"):
                from autocorrect.bert_corrector import correct_with_bert

                bert_result = correct_with_bert(user_text, confidence_threshold=confidence)

            st.markdown("**BERT Context-Aware Correction**")
            hl_orig_b, hl_corr_b = highlight_changes(
                bert_result["original"], bert_result["corrected"]
            )
            st.markdown(
                f'<div class="result-box">{hl_corr_b}</div>', unsafe_allow_html=True
            )
            st.caption(format_change_report(bert_result["changes"], mode="bert"))

            if bert_result["changes"]:
                st.markdown(
                    "<div class='info-card'>Changes: "
                    + " ".join(
                        f'<span class="change-pill">{ch["original_word"]} → {ch["corrected_word"]}'
                        f' ({ch["confidence"]:.0%})</span>'
                        for ch in bert_result["changes"]
                    )
                    + "</div>",
                    unsafe_allow_html=True,
                )

elif run_btn:
    st.warning("Please enter some text before clicking Correct.")

# ── Word Suggestions Tool ─────────────────────────────────────────────────────
st.divider()
st.subheader("🔤 Single-Word Spell Checker")
sc1, sc2 = st.columns([2, 1])
with sc1:
    single_word = st.text_input("Enter a word to get spelling suggestions:", placeholder="e.g. amazeng")
with sc2:
    n_sugg = st.number_input("# suggestions", min_value=1, max_value=10, value=5)

if single_word.strip():
    suggestions = get_word_suggestions(single_word.strip(), n=n_sugg)
    if suggestions:
        st.markdown("**Top suggestions:**")
        cols = st.columns(min(len(suggestions), 5))
        for i, (word, score) in enumerate(suggestions):
            cols[i % 5].metric(label=word, value=f"{score:.1%}", delta=None)
    else:
        st.info("No suggestions found — the word may already be correct.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "Built with [TextBlob](https://textblob.readthedocs.io/) · "
    "[Hugging Face Transformers](https://huggingface.co/docs/transformers/) · "
    "[Streamlit](https://streamlit.io/)  •  "
    "BERT model: `bert-base-uncased`"
)
