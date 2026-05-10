import os
import json
import time
from dotenv import load_dotenv
from plyer import notification

# OpenAI & LangChain Imports
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage
import PyPDF2

load_dotenv()

# --- 1. MEMORY & KNOWLEDGE SETUP ---
class MemoryManager:
    def __init__(self, filepath="memory.json"): 
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump({"history": [], "profile": {"name": "Priya", "college": "UMIT"}}, f)

    def save_chat(self, user_input, agent_output):
        try:
            with open(self.filepath, "r+", encoding="utf-8") as f:
                data = json.load(f)
                data["history"].append({"user": user_input, "agent": agent_output})
                data["history"] = data["history"][-5:] 
                f.seek(0)
                json.dump(data, f, indent=4, ensure_ascii=False)
                f.truncate()
        except Exception as e:
            print(f"Memory Save Error: {e}")

    def load_context(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                return "\n".join([f"User: {c['user']}\nAI: {c['agent']}" for c in data["history"]])
        except Exception:
            return ""

memory = MemoryManager()

# --- 2. TOOLS ---

@tool
def learn_from_pdf(pdf_path: str):
    """Reads a PDF and saves it to the agent's vector database knowledge base."""
    try:
        embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
        reader = PyPDF2.PdfReader(pdf_path)
        text = "".join([page.extract_text() for page in reader.pages if page.extract_text()])
        vector_db = FAISS.from_texts([text], embeddings)
        vector_db.save_local("faiss_index")
        return f"Successfully learned {pdf_path}."
    except Exception as e:
        return f"PDF Error: {str(e)}"

@tool
def ask_about_my_documents(question: str):
    """Searches through learned PDFs for accurate answers based on your documents."""
    try:
        embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
        vector_db = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
        docs = vector_db.similarity_search(question)
        return docs[0].page_content[:1500] 
    except:
        return "I don't have any documents in memory."

@tool
def list_my_files(directory_path: str = "."):
    """Lists files in the current directory."""
    return f"Files: {', '.join(os.listdir(directory_path))}"

@tool
def create_new_file(filename: str, content: str):
    """Creates a new text file with UTF-8 support for emojis."""
    try:
        with open(filename, "w", encoding="utf-8") as f: 
            f.write(content)
        return f"File {filename} created successfully."
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def send_desktop_notification(title: str, message: str):
    """Sends a Windows desktop alert."""
    try:
        notification.notify(title=title, message=message, app_name="PriyaAgent", timeout=5)
        return "Notification sent."
    except:
        return "Notification failed."

# Global tool instances
search_tool = DuckDuckGoSearchRun()

# --- 3. RECURSIVE BRAIN (The ReAct Loop) ---

def get_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found!")
    return ChatOpenAI(model="gpt-4o-mini", openai_api_key=api_key, temperature=0)

def run_agent(user_query):
    llm = get_llm()
    tools_list = [list_my_files, create_new_file, send_desktop_notification, 
                  learn_from_pdf, ask_about_my_documents, search_tool]
    
    # Bind tools to the LLM
    llm_with_tools = llm.bind_tools(tools_list)
    available_tools = {t.name: t for t in tools_list}
    available_tools["duckduckgo_search"] = search_tool

    history = memory.load_context()
    system_prompt = (
        f"You are an AI Assistant for Priya Pandey, a 1st Year B.Tech student at UMIT. "
        f"Today is {time.strftime('%A, %B %d, %Y')}. "
        f"\n\nRecent History:\n{history}\n\nTask: {user_query}"
    )
    
    messages = [HumanMessage(content=system_prompt)]

    # This loop manages the "Thought -> Action -> Observation" process
    for i in range(5):
        try:
            ai_msg = llm_with_tools.invoke(messages)
            messages.append(ai_msg)

            # If the AI provides a final answer instead of a tool call, we stop
            if not ai_msg.tool_calls:
                memory.save_chat(user_query, ai_msg.content)
                return ai_msg.content

            # If there are tool calls, execute them
            for tool_call in ai_msg.tool_calls:
                tool_name = tool_call['name']
                print(f"-> Executing: {tool_name}") 
                tool_result = available_tools[tool_name].invoke(tool_call['args'])
                
                # Feedback the result into the conversation
                messages.append(ToolMessage(tool_call_id=tool_call["id"], content=str(tool_result)))

        except Exception as e:
            return f"Agent Logic Error: {str(e)}"
    
    return "Task exceeded maximum autonomous steps."

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("-q", "--query", default="Hello")
    args = parser.parse_args()
    print(run_agent(args.query))