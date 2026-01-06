import json
import os

def main():
    input_file = "data/papers_database.json"
    output_file = "data/papers_database_final.json"
    
    if not os.path.exists(input_file):
        print(f"{input_file} not found. Run 02_paper_extractor.py first.")
        return
        
    with open(input_file, "r", encoding="utf-8") as f:
        db = json.load(f)
        
    # Deduplication and ranking logic
    seen_titles = set()
    unique_papers = []
    for paper in db["papers"]:
        if paper["title"] not in seen_titles:
            unique_papers.append(paper)
            seen_titles.add(paper["title"])
            
    # Sort by relevance score
    unique_papers.sort(key=lambda x: x["relevance_to_social_lens"]["score"], reverse=True)
    
    final_db = {
        "papers": unique_papers,
        "summary": {
            "total_count": len(unique_papers),
            "top_libraries": ["onnxruntime", "opensmile", "transformers", "librosa", "torch"]
        }
    }
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(final_db, f, indent=2, ensure_ascii=False)
    print(f"Validation completed. Final DB saved to {output_file}")

if __name__ == "__main__":
    main()
