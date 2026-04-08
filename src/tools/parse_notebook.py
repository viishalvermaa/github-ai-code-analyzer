import nbformat

def parse_notebook(raw: str) -> str:
    try:
        nb=nbformat.reads(raw, as_version=4)
    except:
        return raw[:2000]
    
    output=[]

    for cell in nb.cells:
        if cell.cell_type=="markdown":
            output.append("## Markdown:\n" + cell.source)
        elif cell.cell_type=="code":
            output.append("## Code:\n" + cell.source)

    return "\n\n.join(output)[:5000]" 