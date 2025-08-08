# streamlit_app/app.py
import streamlit as st

st.title("PaperBreeze: Research Paper Assistant 📃🍃")

uploaded_file = st.file_uploader("Upload your research paper (PDF)", type=["pdf"])

if uploaded_file:
    st.info("Processing your document...")
    # TODO: Call backend API to process PDF and show loading spinner
    with st.spinner('Extracting content and indexing...'):
        # Simulate processing
        import time
        time.sleep(2)
        st.success("Document processed and indexed!")
    st.header("Chat with your paper")
    user_input = st.text_input("Ask a question about your paper:")
    if user_input:
        with st.spinner('Retrieving context and generating answer...'):
            # TODO: Call backend chat API
            time.sleep(1)
            st.write("**Answer:** This is a placeholder answer.") 