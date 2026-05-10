# Autonomous Task Automator 🤖

An advanced AI Research Agent built to bridge the gap between information search and meaningful action. This system functions as a **Reasoning Engine** that can interact with the web, process technical documents, and manage local files autonomously.

## 🚀 Overview
The **Autonomous Task Automator** is designed to solve "Tool Fatigue" by automating multi-step workflows. Unlike standard chatbots, this agent utilizes a **Recursive ReAct (Reasoning and Acting) Loop**, allowing it to think, act via tools, and observe results until a complex objective is met.

## ✨ Key Features
* **Recursive Reasoning:** Uses a Thought-Action-Observation cycle to solve multi-step directives.
* **Agentic RAG Pipeline:** Ingests technical PDFs into a local **FAISS Vector Database** for document-specific intelligence.
* **Real-Time Web Integration:** Uses **DuckDuckGo/Tavily** to synthesize live web data with internal knowledge.
* **Persistent State Management:** Implements a local JSON-based memory manager to track user profiles and conversation history.
* **System Interaction:** Capable of creating local files and triggering desktop notifications.

## 🛠️ Tech Stack
* **Language:** Python 3.12
* **LLM Brain:** OpenAI GPT-4o-mini
* **Orchestration:** LangChain (Custom Tool Binding)
* **Vector Database:** FAISS (Facebook AI Similarity Search)
* **Interface:** Streamlit
* **Embeddings:** OpenAI text-embedding-3-small (1536-dim)

   git clone [https://github.com/your-username/Autonomous-Task-Automator.git](https://github.com/your-username/Autonomous-Task-Automator.git)
   cd Autonomous-Task-Automator
