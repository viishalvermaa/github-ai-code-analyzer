import os
import requests
from src.config.settings import GITHUB_TOKEN, EXCLUDE_EXT

class GitHubRepoParser:
    """
    Handles:
    - Parsing GitHub repo url
    - Fetching repo files recursively
    - Building structured tree
    """

    def __init__(self):
        # Create session for better performance
        self.session=requests.Session()

        # Add GitHub token if available (avoids rate limits)
        if GITHUB_TOKEN:
            self.session.headers.update({
                "Authorization": f"token {GITHUB_TOKEN}"
            })

    def extract_owner_repo(self, repo_url: str):
        """
        Extract owner repo and name from URL
        """

        parts=repo_url.strip().split("github.com/")[-1].split("/")
        return parts[0], parts[1]
    
    def _get_extension(self, filename: str):
        """
        Get file extension
        Example: main.py -> .py
        """

        return os.path.splitext(filename)[1]
    
    def _is_excluded(self, filename: str):
        """
        Check if file should be ignored
        """

        return any(filename.endswith(ext) for ext in EXCLUDE_EXT)
    
    def _fetch_recursive(self, owner, repo, path=""):
        """
        Recursively fetch all files using GitHub API
        """

        url=f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
        response=self.session.get(url)

        # Handle API errors
        if response.status_code !=200:
            raise Exception(f"GitHub API Error: {response.status_code} - {response.text}")
        
        data=response.json()
        files=[]

        # If response is a single file
        if isinstance(data, dict) and data.get("type")=="file":
            return [data]
        
        # If response is a dictionary
        for item in data:
            if item["type"]=="dir":
                # Recursively fetch subdirectory
                files.extend(self._fetch_recursive(owner, repo, item["path"]))
            elif item["type"]=="file":
                files.append(item)

        return files
    
    def get_repo_tree(self, repo_url: str):
        """
        Main function:
        Returns nested dictionary representing repo structure
        """

        owner, repo=self.extract_owner_repo(repo_url)
        print(f"Fetching repository: {owner}/{repo}")

        all_files=self._fetch_recursive(owner, repo)

        tree={}

        for file in all_files:
            path=file["path"]

            # Skip unwanted files
            if self._is_excluded(path):
                continue
            ext=self._get_extension(path)

            metadata={
                "path":path,
                "type":"file",
                "ext":ext,
                "size":file.get("size",0),
                "url":file.get("download_url")
            }

            # Build nested structure
            parts=path.split("/")
            current=tree

            for folder in parts[:1]:
                current=current.setdefault(folder,{})

            current[parts[-1]]=metadata

        print(f"Total files processed: {len(all_files)}")

        return tree