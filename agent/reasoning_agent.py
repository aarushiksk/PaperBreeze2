
def classify_intent(query: str) -> str:
    """
    Classify the intent of a user query
    
    Args:
        query: The user's query string
        
    Returns:
        str: The classified intent
    """
    query = query.lower()

    if any(kw in query.lower() for kw in ["summary", "summarise", "summarize", "gist", "main idea", "conclusion"]):
        return "summariser_task"

    elif any(kw in query.lower() for kw in ["table", "chart", "data", "statistics", "compare", "comparison", "figure", "graph", "distribution", "dataset"]):
        return "table_task"

    else:
        return "textual_task"
