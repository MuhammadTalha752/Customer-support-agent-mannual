# Customer Support Agent – Manual

An **AI-powered Customer Support Agent built from scratch using Python**. The system can handle customer registration, complaint registration, complaint status checking, customer complaint history, and knowledge-base queries.

The agent uses a combination of **LLM-based intent detection, conversation state management, SQLite database, and RAG-based knowledge retrieval** to provide customer support.

## 📌 Project Overview

The Customer Support Agent is designed to automate common customer support tasks.

The agent understands the user's request, identifies the required action, collects missing information through multi-turn conversations, and performs the appropriate operation.

### Main Features

* 👤 Customer Registration
* 📝 Complaint Registration
* 🔍 Complaint Status Checking
* 📋 Customer Complaint History
* 📚 Knowledge Base Questions
* 💬 Multi-turn Conversations
* 🧠 LLM-based Intent Detection
* 🔎 RAG-based Knowledge Retrieval
* 💾 SQLite Database
* 🛠️ Tool-based Agent Operations

## 🧠 Agent Workflow

```text
User Query
    ↓
Intent Detection
    ↓
Conversation State
    ↓
Select Required Tool
    ↓
Database / Knowledge Base
    ↓
Process Result
    ↓
Agent Response
```

## 🔧 Technologies Used

* Python
* LLM
* Groq
* SQLite
* SQLAlchemy
* Pydantic
* RAG
* Embeddings
* Vector Search
* Git & GitHub

## 📚 Knowledge Base

The agent uses a knowledge base containing information about:

* App in Snap services
* Complaint policies
* Common customer questions
* Technical support information

The documents are processed into chunks and indexed for retrieval.

Example services include:

* Mobile App Development
* Web App Development
* Custom Software Development
* UI/UX Design
* Application Maintenance
* Technical Support

## 💬 Supported Intents

The agent can identify common customer requests such as:

* `register_complaint`
* `check_complaint`
* `customer_complaints`
* `knowledge`

## 🗄️ Database

The project uses **SQLite** to store customer and complaint information.

Example complaint numbers:

```text
CMP-00001
CMP-00002
CMP-00003
```

The database stores customer information and complaint records so that complaints can be registered and checked later.

## 🧪 Testing

The main components of the agent were tested individually and together.

### Tests Completed

```text
✓ Pydantic Schema Tests
✓ Database Model Tests
✓ Customer Creation
✓ Complaint Registration
✓ Complaint Status Checking
✓ Customer Complaint History
✓ Knowledge Base Search
✓ LLM Intent Detection
✓ Multi-turn Conversation
```

Example multi-turn interaction:

```text
User: My internet service is not working.

Agent: What is your customer ID?

User: 1

Agent: What category is your complaint?

User: Service Issue

Agent: Complaint registered successfully.
       Complaint Number: CMP-00003
```

## 📁 Project Structure

```text
customer-support-agent/
│
├── app.py
├── agent.py
├── config.py
├── database.py
├── models.py
├── tools.py
├── schemas.py
├── llm.py
├── rag.py
│
├── data/
│   ├── services/
│   ├── policies/
│   └── faqs/
│
├── tests/
│
├── customer_support.db
├── requirements.txt
└── README.md
```

## 🎯 Learning Outcomes

This project provided practical experience with:

* AI agent development
* LLM integration
* Intent detection
* Multi-turn conversations
* Tool-based architecture
* RAG and knowledge retrieval
* Database integration
* Pydantic data validation
* Python project structure
* Testing and debugging

## 🔮 Future Improvements

* Add more customer support intents
* Improve conversation handling
* Expand the knowledge base
* Add authentication
* Improve response quality
* Add a web-based user interface
* Add more automated tests

## 👨‍💻 Author

**Muhammad Talha**

Computer Science Student
