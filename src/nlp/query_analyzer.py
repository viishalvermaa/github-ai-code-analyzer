import re

"""
This module extracts:
- intent (what user wants)
- keywords (important words)
- targets (specific entities like function names)
"""

INTENT_PATTERNS = {
    "function_usage": [
        r"where.*function",
        r"usage of",
        r"where is .* used",
        r"who calls",
    ],
    "architecture": [
        r"architecture",
        r"structure",
        r"design",
    ],
    "flow": [
        r"flow",
        r"pipeline",
        r"execution",
    ],
    "directory": [
        r"what.*folder",
        r"what.*firectory",
    ]
}

def detect_intent(query: str) -> str:
    query=query.lower()

    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, query):
                return intent
    return "general"

def extract_keywords(query: str):
    tokens=re.findall(r"[A-Za-z_]+", query)

    stopwords={"the", "is", "in", "of", "where", "what"}

    keywords=[
        t for t in tokens
        if t.lower() not in stopwords and len(t)>2
    ]

    return keywords[:5]

def extract_targets(query: str):
    targets={}

    # Detect function calls like function_name()
    match=re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(", query)
    if match:
        targets["function"]=match[0]
        return targets

    # Detect phrases like "function preprocess"
    match=re.findall(r"function\s+([A-Za-z_][A-Za-z0-9_]*)", query.lower())
    if match:
        targets["function"]=match[0]
        return targets
    
    # Heuristic: Pick important keyword as possible function
    keywords=extract_keywords(query)
    if keywords:
        targets["possible_target"]=keywords[0]
        return targets

def analyze_query(query: str):
    return {
        "intent": detect_intent(query),
        "keywords": extract_keywords(query),
        "targets": extract_targets(query),
    }