import streamlit as st

from src.github_repo_parser import GitHubRepoParser
from src.utils.flatten_tree import flatten_tree
from src.graph.langgraph_app import build_graph

st.set_page_config(page_title="GitHub Code Analyzer", layout="wide")

st.title("GitHub Repository AI Analyzer")

# Session start initialization
if "repo_loaded" not in st.session_state:
    st.session_state.repo_loaded=False

if "flat_files" not in st.session_state:
    st.session_state.flat_files=None

if "graph" not in st.session_state:
    st.session_state.graph=None

if "chat_history" not in st.session_state:
    st.session_state.chat_history=[]


# Repo input
repo_url=st.text_input("Enter GitHub Repository URL:")

if st.button("Load Repository"):
    if repo_url:
        with st.spinner("Fetching repository..."):
            parser=GitHubRepoParser()
            tree=parser.get_repo_tree(repo_url)
            flat_files=flatten_tree(tree)

            st.session_state.flat_files=flat_files
            st.session_state.graph=build_graph()
            st.session_state.repo_loaded=True
            st.session_state.chat_history=[]

        st.success("Repository loaded successfully!")
    else:
        st.warning("Please enter a valid URL.")

# Chat section
if st.session_state.repo_loaded:
    st.subheader("Chat with Repository")

    # Display chat history
    for chat in st.session_state.chat_history:
        with st.chat_message("user"):
            st.write(chat["q"])
        with st.chat_message("assistant"):
            st.write(chat["a"])

    # User input
    user_query=st.chat_input("Ask a question about the repo...")

    if user_query:
        with st.chat_message("user"):
            st.write(user_query)

        # Build memory context
        history_text="\n".join(
            [f"User: {h['q']}\nAssistant: {h['a']}" for h in st.session_state.chat_history[-3:]]
        )

        state = {
            "query": f"{history_text}\nUser: {user_query}",
            "flat_files": st.session_state.flat_files,
            "intent":"",
            "keywords":[],
            "targets":{},
            "selected_files":[],
            "parsed_outputs":[],
            "final_answer":"",
            "route":""
        }

        with st.spinner("Thinking..."):
            result=st.session_state.graph.invoke(state)

        answer=result["final_answer"]

        with st.chat_message("aassistant"):
            st.write(answer)

        # Store chat
        st.session_state.chat_history.append({
            "q":user_query,
            "a":answer
        })