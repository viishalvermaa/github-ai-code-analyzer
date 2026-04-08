import requests

def fetch_file_content(url: str) -> str:
    """
    Fetch raw file content from github
    """

    try:
        response=requests.get(url, timeout=10)

        # Raise error if failed
        response.raise_for_status()

        return response.text
    
    except Exception as e:
        print(f"[Error] Failed to fetch file: {e}")
        return ""