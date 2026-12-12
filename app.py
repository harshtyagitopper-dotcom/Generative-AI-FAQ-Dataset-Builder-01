import json
import streamlit as st
from faq_builder.prompts import PROMPT_VERSION
from faq_builder.providers import OllamaProvider, MockProvider
from faq_builder.validation import validate_and_deduplicate

st.set_page_config(page_title="FAQ Dataset Builder", page_icon="🧠", layout="wide")
st.title("🧠 Generative AI FAQ Dataset Builder")
st.caption("Turn approved support notes into validated, deduplicated question–answer pairs.")

with st.sidebar:
    st.header("Generation settings")
    mode = st.selectbox("Model mode", ["Mock (offline demo)", "Ollama (local model)"])
    model = st.text_input("Ollama model", value="llama3.2")
    endpoint = st.text_input("Ollama endpoint", value="http://localhost:11434")
    st.info(f"Prompt version: {PROMPT_VERSION}")
    st.caption("Mock mode is deterministic and requires no API key. Ollama mode requires Ollama running locally.")

default_notes = """[NOTE-001]
Customers can track an order from the Orders page. Select the order to view its latest delivery status.
If tracking information is not visible, the order may not have shipped yet.

[NOTE-002]
Standard delivery usually takes 3–5 business days after dispatch. Delivery estimates may vary by location and public holidays.

[NOTE-003]
To request a return, open Orders, select the eligible item, and choose Return. The return option is available only for eligible items within the return window.

[NOTE-004]
Refunds are initiated after the returned item passes inspection. The time taken for the refund to appear depends on the payment provider."""
st.subheader("1. Approved support notes")
notes = st.text_area("Paste approved notes (include note IDs when possible)", value=default_notes, height=260)
approved = st.checkbox("I confirm these notes are approved for use in this demo.", value=True)
col1, col2 = st.columns([1, 3])
with col1:
    run = st.button("Generate FAQ dataset", type="primary", use_container_width=True)
with col2:
    st.caption("Only information supported by the supplied notes should appear in answers.")

if run:
    if not approved:
        st.error("Please confirm that the source notes are approved before processing.")
    elif not notes.strip():
        st.warning("Add at least one support note.")
    else:
        try:
            provider = MockProvider() if mode.startswith("Mock") else OllamaProvider(base_url=endpoint, model=model)
            with st.spinner("Building and validating FAQ pairs..."):
                raw = provider.generate(notes)
                valid, issues = validate_and_deduplicate(raw)
            st.session_state["faqs"] = valid
            st.session_state["issues"] = issues
            st.session_state["raw"] = raw
            st.success(f"Created {len(valid)} unique FAQ pair(s).")
        except Exception as exc:
            st.error(f"Generation failed: {exc}")
            st.info("For Ollama mode, confirm that Ollama is running and the selected model is installed. You can use Mock mode for an offline demo.")

if "faqs" in st.session_state:
    st.subheader("2. Validated FAQ dataset")
    faqs = st.session_state["faqs"]
    if not faqs:
        st.warning("No valid FAQ pairs were produced. Review the notes and validation messages.")
    for i, item in enumerate(faqs, 1):
        with st.expander(f"Q{i}. {item['question']}", expanded=(i == 1)):
            st.write(item["answer"])
            st.caption(f"Source: {item['source_note_id']} · Confidence: {item['confidence']}")
            st.write("**Evidence:**", item["evidence"])
            if item["uncertainty"]:
                st.warning("Uncertainty: " + item["uncertainty"])
    if st.session_state["issues"]:
        with st.expander("Validation and deduplication report"):
            for issue in st.session_state["issues"]:
                st.write("• " + issue)
    payload = {"prompt_version": PROMPT_VERSION, "faq_count": len(faqs), "faqs": faqs}
    st.download_button("Download validated dataset (JSON)", json.dumps(payload, indent=2), "faq_dataset.json", "application/json")
