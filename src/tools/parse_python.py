import ast

def parse_python(raw: str) -> str:
    """
    Extract:
    - imports
    - functions
    - classes
    - docstrings
    """

    try:
        tree=ast.parse(raw)
    except Exception:
        return raw[:2000]   # Fallback if parsing fails
    
    imports=[]
    functions=[]
    classes=[]
    docstrings={}

    for node in ast.walk(tree):

        # Imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        
        if isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)

        # Functions
        if isinstance(node, ast.FunctionDef):
            functions.append(node.name)
            docstrings[node.name]=ast.get_docstring(node) or ""
        
        # Classes
        if isinstance(node, ast.ClassDef):
            classes.append(node.name)
            docstrings[node.name]=ast.get_docstring(node) or ""

    summary=[]

    if imports:
        summary.append("## Imports:\n" + "\n".join(f"- {i}" for i in imports))

    if classes:
        summary.append("## Classes:\n" + "\n".join(f"- {c}" for c in classes))

    if functions:
        summary.append("## Functions:\n" + "\n".join(f"- {f}" for f in functions))

    if docstrings:
        summary.append("## Docstrings:")
        for name, doc in docstrings.items():
            if doc:
                summary.append(f"\n{name}: {doc}")
    
    return "\n".join(summary)