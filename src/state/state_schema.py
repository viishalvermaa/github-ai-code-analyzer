from typing import TypedDict, List, Dict

class RepoState(TypedDict):
    """
    Shared state across all nodes
    """

    query: str
    intent: str
    keywords: List[str]
    targets: Dict

    selected_files: List[Dict]
    parsed_outputs: List[str]

    flat_files:List[Dict]

    final_answer: str

    route: str