import streamlit as st
from core import process_pipeline
import os
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Aero-Research AI", layout="wide")

st.title("🚀 Aero-Research AI")
st.subheader("Multi-Source Agentic RAG Assistant")

api_key = os.getenv("MISTRAL_API_KEY")
if not api_key:
    st.error("MISTRAL_API_KEY is not set in the environment.")
    st.stop()

st.markdown("""
This assistant uses a multi-agent pipeline:
1. **Researcher**: Decides whether to search the web (DuckDuckGo) or your uploaded PDF.
2. **Elaborator**: Drafts a comprehensive answer based on facts.
3. **Critic**: Evaluates the answer out of 10.
""")

uploaded_file = st.file_uploader("Upload a PDF document to chat with (optional)", type=["pdf"])
temp_pdf_path = None
if uploaded_file:
    temp_pdf_path = "temp_uploaded.pdf"
    with open(temp_pdf_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.success("PDF uploaded successfully!")

query = st.text_input("Ask a question (e.g., 'Summarize the document' or 'What is the weather in London?'):")

col_btn1, col_btn2 = st.columns([1, 10])
with col_btn1:
    submit_btn = st.button("Submit")
with col_btn2:
    summarize_btn = st.button("Summarize PDF") if uploaded_file else False

if summarize_btn:
    query = "Please provide a comprehensive summary of the uploaded document."

if submit_btn or summarize_btn:
    if not query:
        st.warning("Please enter a question.")
    else:
        with st.spinner("Pipeline running: Researcher -> Elaborator -> Critic..."):
            result = process_pipeline(query, api_key, temp_pdf_path)
            
            if "error" in result:
                st.error(f"An error occurred: {result['error']}")
            else:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.success("### Elaborated Answer")
                    st.write(result["response"])
                    
                    with st.expander("View Raw Facts (Researcher Output)"):
                        st.write(result["facts"])
                        
                with col2:
                    st.info("### Critic Evaluation")
                    st.write(result["evaluation"])
