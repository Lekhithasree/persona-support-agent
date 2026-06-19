import json
import streamlit as st

from src.classifier import classify_customer_persona
from src.rag_pipeline import LocalRAGPipeline
from src.generator import generate_adaptive_response

st.set_page_config(
    page_title="Persona-Adaptive Support Agent",
    layout="centered"
)

st.title("Persona-Adaptive Customer Support Agent")
st.write(
    "This app detects the customer persona, retrieves knowledge-base content, "
    "generates an adaptive response, and escalates sensitive issues when needed."
)

@st.cache_resource
def load_rag_pipeline():
    rag = LocalRAGPipeline()
    rag.build_index()
    return rag

rag = load_rag_pipeline()

user_message = st.text_area(
    "Enter customer message:",
    placeholder="Example: Our production API key stopped working with a 401 Unauthorized error."
)

if st.button("Generate Support Response"):
    if user_message.strip() == "":
        st.warning("Please enter a customer message.")
    else:
        persona_result = classify_customer_persona(user_message)
        context_chunks = rag.retrieve_context(user_message)

        final_result = generate_adaptive_response(
            user_query=user_message,
            persona=persona_result["persona"],
            context_chunks=context_chunks
        )

        st.subheader("Detected Persona")
        st.success(persona_result["persona"])

        st.subheader("Persona Confidence")
        st.write(persona_result["confidence"])

        st.subheader("Persona Reasoning")
        st.write(persona_result["reasoning"])

        st.subheader("Retrieved Knowledge Base Chunks")

        if not context_chunks:
            st.warning("No relevant knowledge-base content found.")
        else:
            for chunk in context_chunks:
                with st.expander(f"Source: {chunk['source']} | Score: {chunk['score']}"):
                    st.write(chunk["text"])

        st.subheader("Final Support Response")

        if final_result["escalated"]:
            st.error("Escalated to Human Support")
        else:
            st.success("Generated AI Response")

        st.write(final_result["response"])

        if final_result["handoff_json"]:
            st.subheader("Human Handoff JSON")
            st.json(final_result["handoff_json"])
