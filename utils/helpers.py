
def clean_response(content):
    """
    Extracts text from a LangChain response and escapes special characters
    to prevent formatting issues in the UI.
    """
    if isinstance(content, list):
        text = "".join([item.get('text', '') for item in content if isinstance(item, dict)])
    else:
        text = str(content)
    
    # Escape dollar signs to prevent Streamlit from treating them as LaTeX math
    return text.replace("$", r"\$")