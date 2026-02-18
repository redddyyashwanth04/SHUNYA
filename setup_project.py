import os
from pathlib import Path

def create_web_structure():
    structure = {
        "backend": ["main.py", "requirements.txt"],
        "backend/src/campaigns": ["__init__.py", "generator.py", "crawler.py"],
        "backend/src/scoring": ["__init__.py", "model.py"],
        "backend/src/insights": ["__init__.py", "sql_agent.py"],
        "backend/src/utils": ["__init__.py", "llm_client.py"],
        "frontend": ["index.html"],
        "frontend/css": ["style.css"],
        "frontend/js": ["api.js", "dashboard.js"],
        "frontend/pages": [
            "campaigns.html", 
            "pitch.html", 
            "scoring.html", 
            "insights.html", 
            "market.html"
        ],
        "data": ["sample_leads.csv"]
    }

    for folder, files in structure.items():
        Path(folder).mkdir(parents=True, exist_ok=True)
        for file in files:
            file_path = Path(folder) / file
            if not file_path.exists():
                file_path.touch()
                print(f"Created: {file_path}")

    print("\n✅ Web-based MARKET_MINDS structure is ready!")

if __name__ == "__main__":
    create_web_structure()