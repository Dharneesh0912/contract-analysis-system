import os
import streamlit as st

from app import analyze_contract

st.set_page_config(page_title="Contract Analysis", layout="wide")

# --- Custom styling for a more vibrant UI ---
st.markdown(
    """
    <style>
    /* Page background */
    .stApp { background: linear-gradient(160deg, #f5f7ff, #ffffff); }

    /* Sidebar styling */
    .css-1d391kg { background-color: #0b3d91 !important; }
    .css-1d391kg .stButton>button { background-color: #1366d6; }
    .css-1d391kg h1, .css-1d391kg h2, .css-1d391kg h3, .css-1d391kg p { color: #ffffff; }

    /* Card-like sections */
    .card {
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid rgba(0, 0, 0, 0.08);
    }

    /* Make code blocks nicer */
    .stCodeBlock pre {
        border-radius: 10px;
        background: rgba(30, 60, 90, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.title("Contract Analysis")
st.sidebar.markdown(
    "Upload a contract (.txt) to extract key info, or use the default contract in `data/contract.txt`."
)

uploaded_file = st.sidebar.file_uploader("Upload contract", type=["txt"])
show_raw = st.sidebar.checkbox("Show raw contract text", value=True)

contract_source = "data/contract.txt"
contract_path = os.path.join(os.path.dirname(__file__), "data", "contract.txt")
contract_text = None

if uploaded_file is not None:
    contract_source = uploaded_file.name
    try:
        contract_text = uploaded_file.getvalue().decode("utf-8")
    except Exception:
        contract_text = uploaded_file.getvalue().decode("utf-8", errors="replace")

st.markdown(
    """
    <div style=\"display:flex; align-items:center; gap:14px;\">
      <div style=\"font-size:46px;\">📄</div>
      <div>
        <h1 style=\"margin:0; color:#0b3d91;\">Contract Analysis</h1>
        <p style=\"margin:4px 0 0 0; font-size:16px; color:#3a3a3a;\">
          Extract key contract terms in seconds — no setup required.
        </p>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if contract_text is not None:
    result = analyze_contract(text=contract_text, source_name=contract_source)
else:
    result = analyze_contract(filepath=contract_path, source_name=contract_source)

if result.get("error"):
    st.error(result["error"])
    st.stop()

col1, col2 = st.columns([2, 3])

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Key Entities")
    st.write(f"**Source:** {contract_source}")
    effective = result.get("effective_date") or "Not found"
    color = "#0b875b" if result.get("effective_date") else "#d00000"
    st.markdown(
        f"<div style='font-size:18px; margin-top: 8px;'><strong>Effective Date:</strong> "
        f"<span style='color:{color};'>{effective}</span></div>",
        unsafe_allow_html=True,
    )

    st.markdown("**Parties Identified**")
    if result.get("parties"):
        for p in sorted(result["parties"]):
            st.write(f"- {p}")
    else:
        st.write("_Not found_")

    st.markdown("---")
    st.markdown(
        "⚙️ *Tip:* Use the sidebar to upload a different contract or toggle display options.*"
    )
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Contract Preview")
    if show_raw:
        with st.expander("Show contract text", expanded=True):
            st.code(result.get("text") or "", language="text")
    else:
        st.info("Enable 'Show raw contract text' in the sidebar to view the document.")
    st.markdown('</div>', unsafe_allow_html=True)

st.write("---")
st.caption("`analyze_contract` uses simple regex patterns; results are best-effort and may not cover all contract formats.")
