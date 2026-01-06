import os
import json
import urllib.request
import time
from typing import List, Dict

def search_arxiv(query: str, max_results: int = 5) -> List[Dict]:
    """Search arXiv API for papers."""
    base_url = "http://export.arxiv.org/api/query?"
    query_param = f"search_query=all:{urllib.parse.quote(query)}"
    params = f"{query_param}&start=0&max_results={max_results}&sortBy=relevance&sortOrder=descending"
    
    url = base_url + params
    print(f"Searching: {url}")
    
    with urllib.request.urlopen(url) as response:
        content = response.read().decode('utf-8')
        # Parsing basic atom feed (simplified for demo/immediate use)
        # In a real scenario, we'd use feedparser
        return [{"query": query, "raw_content": content[:500] + "..."}]

def main():
    research_areas = [
        "sarcasm detection multimodal audio visual prosody",
        "explainable AI emotion recognition SHAP attention",
        "autism neurodivergent dialogue AI LLM",
        "edge AI ONNX SAPEON deployment"
    ]
    
    results = []
    os.makedirs("results/papers", exist_ok=True)
    
    for area in research_areas:
        print(f"Processing area: {area}")
        papers = search_arxiv(area)
        results.extend(papers)
        time.sleep(1) # Be nice to API
        
    with open("search_log.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("Search completed. Results saved to search_log.json")

if __name__ == "__main__":
    main()
