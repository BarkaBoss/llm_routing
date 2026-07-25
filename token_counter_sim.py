import streamlit as st

# Pricing per 1 Million tokens (USD)
PRICING = {
    "Gemini 2.5 Flash": {"input": 0.30, "output": 2.50},
    "Gemini 2.5 Pro": {"input": 1.25, "output": 10.00},
}

st.set_page_config(page_title="Gemini Token Cost Estimator", page_icon="👨🏿‍💻")

st.title("<GDG Abuja> Gemini Token & Cost Estimator")
st.markdown("Estimate token usage and API costs before making requests.")

# --- Inputs ---
st.subheader("1. Configure Request")
col1, col2 = st.columns(2)

with col1:
    selected_model = st.selectbox("Select Model", options=list(PRICING.keys()))

with col2:
    expected_words = st.slider("Expected Output Length (Words)", min_value=10, max_value=2000, value=250)

prompt_text = st.text_area("Input Prompt", height=200, placeholder="Paste your prompt or document text here...")

# --- Calculations ---
# Rule of thumb: 1 token ≈ 4 English characters
input_chars = len(prompt_text)
estimated_input_tokens = input_chars // 4 if input_chars > 0 else 0

# Rule of thumb: 1 word ≈ 1.33 tokens
estimated_output_tokens = int(expected_words * 1.33)
total_tokens = estimated_input_tokens + estimated_output_tokens

# Cost calculation (Price per 1M tokens)
input_cost = (estimated_input_tokens / 1_000_000) * PRICING[selected_model]["input"]
output_cost = (estimated_output_tokens / 1_000_000) * PRICING[selected_model]["output"]
total_cost = input_cost + output_cost

st.divider()

# --- Results Dashboard ---
st.subheader("2. Estimated Usage & Cost")

metric_col1, metric_col2, metric_col3 = st.columns(3)
metric_col1.metric("Input Tokens", f"{estimated_input_tokens:,}")
metric_col2.metric("Output Tokens", f"{estimated_output_tokens:,}")
metric_col3.metric("Total Tokens", f"{total_tokens:,}")

st.markdown("### Estimated Cost (USD)")
cost_col1, cost_col2, cost_col3 = st.columns(3)
cost_col1.metric("Input Cost", f"${input_cost:,.5f}")
cost_col2.metric("Output Cost", f"${output_cost:,.5f}")
cost_col3.metric("Total Cost", f"${total_cost:,.5f}")

st.caption("*Note: This is an estimation based on character and word counts. Actual token counts depend on the specific model's tokenizer. Code snippets and non-English languages may use more tokens.*")