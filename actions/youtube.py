import webbrowser
import urllib.parse
import requests
from ddgs import DDGS

def search_and_play(parameters: dict) -> str:
    """Search YouTube and open the first result."""
    query = parameters.get("query", "").strip()

    if not query:
        return "No search query provided."

    try:
        # search youtube via duckduckgo
        with DDGS() as ddgs:
            results = list(ddgs.videos(
                f"{query} site:youtube.com",
                max_results=5
            ))

        if results:
            # get first youtube result
            for r in results:
                url = r.get("content", "")
                if "youtube.com/watch" in url:
                    webbrowser.open(url)
                    title = r.get("title", query)
                    return f"Playing '{title}' on YouTube, Boss."

        # fallback — open youtube search directly
        encoded = urllib.parse.quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded}"
        webbrowser.open(url)
        return f"Opened YouTube search for '{query}', Boss."

    except Exception as e:
        # fallback on any error
        encoded = urllib.parse.quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded}"
        webbrowser.open(url)
        return f"Opened YouTube search for '{query}', Boss."


def open_youtube(parameters: dict) -> str:
    """Open YouTube homepage."""
    webbrowser.open("https://www.youtube.com")
    return "Opened YouTube, Boss."


def handle_youtube(parameters: dict) -> str:
    action = parameters.get("action", "").strip().lower()

    if action == "play":
        return search_and_play(parameters)
    elif action == "open":
        return open_youtube(parameters)

    # if no action, treat as play if query exists
    if parameters.get("query"):
        return search_and_play(parameters)

    return open_youtube(parameters)