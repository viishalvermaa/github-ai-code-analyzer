import time

from langgraph.graph import StateGraph, START, END

from src.state.state_schema import RepoState
from src.nlp.query_analyzer import analyze_query
from src.utils.file_selector import select_relevant_files
from src.utils.fetch_blob import fetch_file_content
from src.tools.parse_python import parse_python
from src.tools.parse_markdown import parse_markdown
from src.llm.llm_client import LLMClient


# Node 1: Query Analysis
def query_node(state: RepoState):
    result=analyze_query(state["query"])

    state["intent"]=result["intent"]
    state["keywords"]=result["keywords"]
    state["targets"]=result["targets"]

    return state

# Decision Node
def decision_node(state: RepoState):
    """
    Decide route based on intent
    """

    if state["intent"]=="function_usage":
        state["route"]="function"
    else:
        state["route"]="general"

    return state

# Routing function for conditional edges
def route_fn(state: RepoState):
    return state["route"]

# Node 2: File Selection
def selection_node(state: RepoState):
    flat_files=state["flat_files"]

    selected=select_relevant_files(
        flat_files,
        keywords=state["keywords"],
        max_files=3
    )

    state["selected_files"]=selected
    return state

# Node 3: Parsing
def parsing_node(state: RepoState):
    parsed_outputs=[]

    for file in state["selected_files"]:
        url=file.get("url")
        if not url:
            continue

        content=fetch_file_content(url)
        if not content.strip():
            continue

        if file["ext"]==".py":
            parsed=parse_python(content)
        elif file["ext"] in [".md", ".txt"]:
            parsed=parse_markdown(content)
        else:
            parsed=content[:500]
        
        parsed_outputs.append(f"\n### File: {file['full_path']}\n{parsed}[:1500]")  # Limit per file 1500
    
    state["parsed_outputs"]=parsed_outputs
    return state

# Node 4: LLM Answer
def llm_node(state: RepoState):
    llm=LLMClient()

    context="\n".join(state["parsed_outputs"])[:5000]

    prompt=f"""

    You are an expert software engineer.

    Answer the question clearly and precisely using the repository context.

    Be:
    - concise
    - accurate
    - code-aware

    User Question:
    {state['query']}

    Intent: {state['intent']}
    Keywords: {state['keywords']}
    Targets: {state['targets']}

    Code Context:
    {context}

    
    If not found, say "Not found in the provided files"

    Give the response in less than or equal to 300 words.

    """

    start=time.time()   # Start time
    response=llm.generate(prompt)
    end=time.time()     # End time
    print(f"[DEBUG] LLM Response Time: {end-start:.2f}s")       # Time taken by the LLM to send response


    state["final_answer"]=response
    return state

# Build Graph
def build_graph():
    graph=StateGraph(RepoState)

    graph.add_node("query_node", query_node)
    graph.add_node("decision_node", decision_node)
    graph.add_node("selection_node", selection_node)
    graph.add_node("parsing_node", parsing_node)
    graph.add_node("llm_node", llm_node)

    # START
    graph.add_edge(START, "query_node")

    # Insert decision node
    graph.add_edge("query_node", "decision_node")

    # Conditional routing
    graph.add_conditional_edges(
        "decision_node",
        route_fn,
        {
            "function": "selection_node",
            "general": "selection_node",
        }
    )

    graph.add_edge("selection_node", "parsing_node")
    graph.add_edge("parsing_node", "llm_node")

    # END node
    graph.add_edge("llm_node", END)

    return graph.compile()