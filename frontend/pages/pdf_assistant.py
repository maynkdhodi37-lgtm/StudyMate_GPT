import streamlit as st

from database.db import save_pdf_chat_message
from database.db import get_pdf_chat_history
from database.db import clear_PDF_chat_history

from services.pdf_service import save_upload_pdf,process_pdf

from rag.text_splitter import create_page_chunks

from rag.embedding import create_chunk_embeddings

from rag.vector_store import create_vector_index

from rag.retriever import retriever_relevent_chunks,build_context

from services.ai_service import generate_pdf_answer

def render_pdf_assistant():
    if "pdf_answer" not in st.session_state:
        st.session_state.pdf_answer = None

    st.title("📄 PDF Study Assistant")

    st.caption("Upload your study material and prepare it "
            "for AI-powered question answering.")

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload Your PDF",
        type=['pdf'],
        accept_multiple_files=False
    )

    
    if uploaded_file is None:
        st.info("Upload a PDF file to begin.")

        return

    st.subheader( "📋 File Information")

    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**File:** {uploaded_file.name}")
    with col2:
        size_mb = (uploaded_file.size / (1024 * 1024))

        st.write(f"**Size:** {size_mb:.2f} MB")

    st.divider()

    if st.button("🔍 Process PDF",type="primary",use_container_width=True):

        with st.spinner("Uploading PDF..."):
            save_file = save_upload_pdf(uploaded_file)

        with st.spinner("Extracting PDF text..."):

            result = process_pdf(save_file['file_path'])

            chunks = create_page_chunks(result["pages"])

            embedded_chunks = create_chunk_embeddings(chunks)

            vector_index = create_vector_index(embedded_chunks)

            result["chunks"] = chunks

            result["embedded_chunks"] = (embedded_chunks)

            result["vector_index"] =  vector_index

        st.session_state.pdf_result = result

        st.session_state.pdf_index = vector_index

        st.session_state.pdf_file = (save_file)

        st.success("✅ PDF processed successfully!")

    if ("pdf_result" not in st.session_state):

        return 

    result = (st.session_state.pdf_result)

    st.divider()

    st.subheader("📊 PDF Information")

    col1,col2 = st.columns(2)

    with col1:
        st.metric("📑 Total Pages",
                  result["total_pages"])

    with col2:
        st.metric("📝 Extracted Characters",
                  len(result["text"]))

    st.subheader("📖 Extracted Text")

    if result["text"]:
        st.text_area("PDF Content",result["text"],height=400)

    else:
        st.warning("No text could be extracted from this PDF.")

    st.divider()

    st.subheader("🧩 Text Chunks")

    chunks = result.get("chunks",[])

    st.write(f"Total Chunks: **{len(chunks)}**")

    if chunks:
        for chunk in chunks:
            with st.expander(
                f"📄 Page {chunk['page']}"
                f"• Chunk {chunk['chunk_id']}"
                ):

                st.write(chunk['text'])
    else:
        st.write("No chunks were created.")

    st.divider()

    st.subheader("🧠 Embedding Information")

    embedded_chunks = result.get("embedded_chunks",[])

    if embedded_chunks:
        vector_dimension = len(embedded_chunks[0]["embedding"])

        st.success("✅ PDF chunks successfully converted "
        "into embeddings.")

        st.write(f"**Embedded Chunks:** "
        f"{len(embedded_chunks)}")

        st.write(f"**Vector Dimensions:** "
                 f"{vector_dimension}")
    else:
        st.warning("No embeddings were generated.")

    st.divider()

    st.subheader("🔎 NumPy Vector Search ")

    if "pdf_index" in st.session_state:
        index = st.session_state.pdf_index

        st.success("✅ NumPy vector index created successfully.")

        st.write(f"**Stored Vectors:** {len(index)}")
    else:
        st.write("Vector index has not been created.")

    st.divider()

    st.subheader("💬 Ask Questions About Your PDF")

    question = st.text_input("Ask a question")

    if st.button("🤖 Ask StudyMate",type='primary',use_container_width=True):
        if not question.strip():
            st.warning("Please enter a question.")
        elif "pdf_index" not in st.session_state:
            st.warning("Please process a PDF first.")
        else:
            with st.spinner("🔎 Searching your PDF..."):
                retrieved_chunks = (
                    retriever_relevent_chunks(
                        question = question,
                        vector_index = st.session_state.pdf_index,
                        embedding_chunk = st.session_state.pdf_result["embedded_chunks"],
                        top_k = 5
                        )
                )
            st.session_state.pdf_search_results = (retrieved_chunks)

            if retrieved_chunks:
                context = build_context(retrieved_chunks)

                with st.spinner("🤖 StudyMate_GPT is thinking..."):
                    answer = generate_pdf_answer(question=question,context=context)

                    st.session_state.pdf_answer = answer

                    user = st.session_state.get("user")

                    if user:
                        user_id = user["id"]

                        save_pdf_chat_message(
                            user_id=user_id,
                            pdf_name=st.session_state.pdf_file['original_name'],
                            question=question,
                            answer=answer
                        )

            else:
                st.session_state.pdf_answer = None

                st.warning("No relevant information was found in the PDF.")


    if("pdf_answer" in st.session_state
       and st.session_state.pdf_answer):
        
        st.divider()

        st.subheader("🤖 StudyMate_GPT Answer")

        st.markdown(st.session_state.pdf_answer)

        st.subheader("📚 Sources")
        
        sources = st.session_state.get("pdf_search_results", [])
        
        if sources:
            for source in sources:
                page = source.get("page")
                chunk_id = source.get("chunk_id")
                score = source.get("score", 0)
                
                if page is not None:
                    st.write(
                        f"📄 **Page {page}**  •  "
                        f"🧩 **Chunk {chunk_id}**  •  "
                        f"Similarity: **{score:.3f}**"
                    )
                else:
                    st.write(
                    f"🧩 **Chunk {chunk_id}**  •  "
                    f"Similarity: **{score:.3f}**"
            )
        else:
            st.warning("No source information available.")


        st.divider()

        st.subheader("🕘 PDF Chat History")

        user = st.session_state.get("user")

        if user:
            user_id = user["id"]

            if st.button("🗑️ Clear PDF Chat History"):
                clear_PDF_chat_history(user_id)

                st.success("PDF chat history cleared successfully.")

                st.rerun()

        user = st.session_state.get("user")
        
        if user:
            user_id = user["id"]
            
            history = get_pdf_chat_history(user_id=user_id,limit=20)

            if history:
                for item in history:
                    with st.expander(
                        f"📄 {item['pdf_name']} • {item['created_at']}"
                    ):
                        st.markdown("### ❓Question")
                        st.write(item["question"])

                        st.markdown("### 🤖 Answer")
                        st.markdown(item["answer"])
            else:
                st.info("No PDF chat history found.")
        else:
            st.warning("User session not found.")
    