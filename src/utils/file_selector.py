def select_relevant_files(flat_files, keywords=None, max_files=5):
    """
    Select most relevant files based on keywords for analysis.

    Strategy:
    - Prioritize .py files
    - Then markdown
    - Limit to max_files
    """

    if keywords is None:
        keywords=[]

    selected=[]
    selected_paths=set()

    # Keyword-based selection
    for file in flat_files:
        path=file.get("full_path", "").lower()

        if any(keyword.lower() in path for keyword in keywords):
            if path not in selected_paths:
                selected.append(file)
                selected_paths.add(path)
        
        if len(selected) >= max_files:
            return selected

    # Fallback to python files
    for file in flat_files:
        if file.get("ext") == ".py":
            path=file.get("full_path")

            if path not in selected_paths:
                selected.append(file)
                selected_paths.add(path)

        if len(selected)>=max_files:
            return selected
        
    # Fallback to markdown if needed
    for file in flat_files:
        if file.get("ext") in [".md", ".txt"]:
            path=file.get("full_path")

            if path not in selected_paths:
                selected.append(file)
                selected_paths.add(path)
        
        if len(selected)>=max_files:
            return selected
    
    return selected