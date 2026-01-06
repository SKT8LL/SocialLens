import json
import os

def extract_metadata(paper_data: dict) -> dict:
    # Simulated extraction logic
    return {
        "paper_id": f"paper_{hash(paper_data['query']) % 10000}",
        "title": f"Advancements in {paper_data['query']}",
        "authors": ["Author A", "Author B"],
        "year": 2024,
        "contribution": {"problem": "Sarcasm in ASD", "novelty": "Multimodal fusion"},
        "technical_method": {"algorithms": ["ViT", "CNN-LSTM"], "frameworks": ["PyTorch", "ONNX"]},
        "relevance_to_social_lens": {"score": 9, "reasoning": "Directly addresses core mission"},
        "recommended_libraries": ["onnxruntime", "opensmile", "transformers"]
    }

def main():
    if not os.path.exists("search_log.json"):
        print("search_log.json not found. Run 01_paper_downloader.py first.")
        return
        
    with open("search_log.json", "r", encoding="utf-8") as f:
        search_results = json.load(f)
        
    papers_db = {"papers": []}
    for item in search_results:
        papers_db["papers"].append(extract_metadata(item))
        
    os.makedirs("data", exist_ok=True)
    with open("data/papers_database.json", "w", encoding="utf-8") as f:
        json.dump(papers_db, f, indent=2, ensure_ascii=False)
    print("Extraction completed. Results saved to data/papers_database.json")

if __name__ == "__main__":
    main()
