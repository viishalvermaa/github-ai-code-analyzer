import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN=os.getenv("GITHUB_TOKEN")
GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")

GITHUB_API_BASE="https://api.github.com/repos/"
GITHUB_RAW_BASE="https://raw.githubusercontent.com/"

EXCLUDE_EXT={
    ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".pdf", ".zip", ".git", ".github"
}