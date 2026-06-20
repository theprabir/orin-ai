from ddgs import DDGS

def web_search(parameters: dict) -> str:
    query = parameters.get("query", "").strip()

    if not query:
        return "No search query provided."

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))

        if not results:
            return f"No results found for '{query}'."

        # short summary — one sentence per result
        lines = []
        for r in results:
            title = r.get("title", "").strip()
            body  = r.get("body", "").strip()

            # take only first sentence of body
            first_sentence = body.split(".")[0].strip()
            if first_sentence:
                lines.append(f"{title}: {first_sentence}.")

        summary = " | ".join(lines)
        return f"Here are the top results: {summary}"

    except Exception as e:
        return f"Search failed: {str(e)}"