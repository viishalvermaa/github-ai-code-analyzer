from src.github_repo_parser import GitHubRepoParser

from src.utils.flatten_tree import flatten_tree
from src.utils.fetch_blob import fetch_file_content
from src.utils.file_selector import select_relevant_files

from src.tools.parse_python import parse_python
from src.tools.parse_markdown import parse_markdown

from src.llm.llm_client import LLMClient

from src.nlp.query_analyzer import analyze_query

from src.graph.langgraph_app import build_graph



if __name__=="__main__":
    parser=GitHubRepoParser()

    repo_url="https://github.com/viishalvermaa/llm-costtracker"

    print("\nIndexing repository...\n")

    # Get repo tree
    tree=parser.get_repo_tree(repo_url)

    # Flatten tree
    flat_files=flatten_tree(tree)

    print(f"\nRepository loaded with {len(flat_files)} files")

    graph=build_graph()

    # Conversational memory
    chat_history=[]

    print("\nChat with you repository (type 'exit' to quit)\n")


    while True:

        # Ask user question
        user_query=input("\nYou: ").strip()

        # Exit condition
        if user_query.lower() in {"exit", "quit", "bye"}:
            print("\nExiting chat. Goodbye!\n")
            break

        if not user_query:
            print("Please enter a valid question.")
            continue

        # Build conversational context
        history_text="\n".join(
            [f"User: {h['q']}\nAssistant: {h['a']}" for h in chat_history[-3:]]
        )
            

        state = {
            "query":f"{history_text}\nUser: {user_query}",
            "flat_files":flat_files,
            "intent":"",
            "keywords":[],
            "targets":{},
            "selected_files":[],
            "parsed_outputs":[],
            "final_answer":"",
            "route":""
        }

        print("\nThinking...\n")

        result=graph.invoke(state)

        answer=result["final_answer"]

        print("\nLLM ANSWER:\n")
        print(answer)

        # Store memory
        chat_history.append({
            "q":user_query,
            "a":answer
        })




        # -------------------------------------------------------------------------------

        # query_data=analyze_query(user_query)

        # print("\nQuery Analysis:")
        # print(query_data)

        # # Select multiple relevant files
        # selected_files=select_relevant_files(
        #     flat_files,
        #     keywords=query_data['keywords'],
        #     max_files=5
        # )

        # print(f"\nSelected {len(selected_files)} relevant files for analysis")
        # for f in selected_files:
        #     print("-", f["full_path"])

        # parsed_outputs=[]
        
        # for file in selected_files:

        #     print("\Processing file:", file["full_path"])

        #     url=file.get("url")
        #     if not url:
        #         continue

        #     content=fetch_file_content(url)
        #     if not content.strip():
        #         continue

        #     # Parse based on extension
        #     if file["ext"]==".py":
        #         parsed=parse_python(content)
        #     elif file["ext"] in [".md",".txt"]:
        #         parsed=parse_markdown(content)
        #     else:
        #         parsed=content[:500]
            
        #     parsed_outputs.append(f"\n### File: {file['full_path']}\n{parsed}")
        
        # combined_context="\n".join(parsed_outputs)


        # # Create Prompt
        # prompt=f"""
        # You are an expert software engineer.

        # User Question:
        # {user_query}

        # Intent: {query_data['intent']}
        # Keywords: {query_data['keywords']}
        # Targets: {query_data['targets']}

        # Relevant Files:
        # {[f['full_path'] for f in selected_files]}

        # Code Context:
        # {combined_context}

        # Answer the question clearly and precisely based on the code.
        # If not found, say "Not found in the provided files"

        # Give the response in less than or equal to 300 words.
        # """

        # # Get response from LLM
        # response=llm.generate(prompt)

        # print("\n LLM ANSWER:\n")
        # print(response)