def flatten_tree(tree, parent_path=""):
    """
    Converts nested repo structure into flat list of files.
    """

    files=[]

    for key,value in tree.items():

        # CASE 1: Folder (no 'type' key)
        if isinstance(value, dict) and "type" not in value:
            # Recursively go inside the folder
            files.extend(
                flatten_tree(value, parent_path+key+"/")
            )
        
        # CASE 2: File
        elif isinstance(value, dict) and value.get("type")=="file":
            # Add file with full path
            files.append({
                **value,
                "full_path":parent_path+key
            })
    
    return files