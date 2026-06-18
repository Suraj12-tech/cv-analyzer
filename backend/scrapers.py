import requests
import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def get_github_data(username):
    headers = {}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    try:
        
        profile_res = requests.get(
            f"https://api.github.com/users/{username}",
            headers=headers, timeout=10
        )
        if profile_res.status_code != 200:
            return {"error": f"GitHub user '{username}' nahi mila"}

        profile = profile_res.json()

      
        repos_res = requests.get(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=10",
            headers=headers, timeout=10
        )
        repos = repos_res.json() if repos_res.status_code == 200 else []

       
        languages = {}
        for repo in repos:
            if repo.get("language"):
                lang = repo["language"]
                languages[lang] = languages.get(lang, 0) + 1

        return {
            "username":    username,
            "name":        profile.get("name", ""),
            "bio":         profile.get("bio", ""),
            "public_repos": profile.get("public_repos", 0),
            "followers":   profile.get("followers", 0),
            "following":   profile.get("following", 0),
            "top_languages": sorted(languages, key=languages.get, reverse=True)[:5],
            "top_repos": [
                {
                    "name":        r.get("name"),
                    "description": r.get("description", ""),
                    "stars":       r.get("stargazers_count", 0),
                    "language":    r.get("language", ""),
                    "url":         r.get("html_url", "")
                }
                for r in repos[:5]
            ]
        }

    except Exception as e:
        return {"error": str(e)}


def get_linkedin_data(linkedin_url):
    
    try:
        parts = linkedin_url.rstrip("/").split("/")
        username = parts[-1] if parts else "unknown"
        return {
            "username": username,
            "url":      linkedin_url,
            "note":     "LinkedIn data manually review karo — API restricted hai",
            "profile_exists": True
        }
    except Exception as e:
        return {"error": str(e)}