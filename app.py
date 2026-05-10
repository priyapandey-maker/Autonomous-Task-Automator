import streamlit as st
import os
import shutil
from agent import run_agent, memory

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🤖",
    layout="wide"
)

# --- 2. STATE MANAGEMENT (RESET SYSTEM) ---
def clear_chat():
    """Wipes the local memory files and resets the Streamlit UI state."""
    # Delete the JSON chat history
    if os.path.exists("memory.json"):
        os.remove("memory.json")
    
    # Delete the FAISS vector database folder
    if os.path.exists("faiss_index"):
        shutil.rmtree("faiss_index")
    
    # Clear the local copy of any uploaded PDFs
    for file in os.listdir("."):
        if file.endswith(".pdf"):
            os.remove(file)
            
    # Reset all Streamlit session state keys
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    
    st.rerun()

# --- 3. SIDEBAR: KNOWLEDGE MANAGEMENT ---
with st.sidebar:
    st.title("📚 Knowledge Base")
    st.markdown("---")
    st.info("Upload your *B.Tech Syllabus* or *Textbooks* here to teach the agent.")
    
    uploaded_file = st.file_uploader("Upload a PDF document", type="pdf")
    
    if uploaded_file:
        # Save the file locally so agent.py can find it
        with open(uploaded_file.name, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        if st.button("🚀 Teach Agent this PDF", use_container_width=True):
            with st.spinner("Analyzing and indexing document..."):
                # Call the agent to process the file
                result = run_agent(f"Learn from the file '{uploaded_file.name}'")
                st.success(result)

    st.markdown("---")
    st.subheader("System Control")
    if st.button("🗑️ Clear Chat & Memory", use_container_width=True):
        clear_chat()
        st.success("System Reset Successfully!")

# --- 4. MAIN USER INTERFACE ---
st.title("🤖 Autonomous Task Automator")
st.markdown(f"*Computer Engineering Assistant (UMIT)*")

# Display a snippet of recent history for context
with st.expander("📝 View Recent Conversation History"):
    history_text = memory.load_context()
    if history_text:
        st.text(history_text)
    else:
        st.write("No history found. Start a new conversation below!")

# User Input Section
query = st.text_input("Enter your command:", placeholder="e.g., Search for Dijkstra's algorithm and save it to 'Notes.txt'...")

if st.button("Execute Task"):
    if query:
        # Use st.status to show the "Thinking" process clearly to the user
        with st.status("Agent is working...", expanded=True) as status:
            try:
                st.write("⚙️ Thinking and Chaining Tools...")
                response = run_agent(query)
                
                st.subheader("Final Result:")
                st.info(response)
                
                status.update(label="Task Successfully Completed!", state="complete", expanded=False)
            except Exception as e:
                st.error(f"Error during execution: {e}")
                status.update(label="Execution Failed", state="error")
    else:
        st.warning("Please enter a command for the agent.")

# --- 5. FOOTER ---
st.divider()
st.caption(" B.Tech 1st Year | UMIT, SNDT Women's University | Project 2026")