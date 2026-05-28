#!/usr/bin/env python3

from urllib.request import urlretrieve

import arxiv
import time
from pathlib import Path

PAPERS = {
    # Group 1: RAG Fundamentals
    "2005.11401": "01_lewis2020_rag_original",
    "2004.04906": "02_karpukhin2020_dpr",
    # Group 2: Chunking & retrieval
    "2312.06648": "03_liu2023_lost_in_the_middle",
    "2409.04431": "04_wang2024_rag_best_practices",
    # Group 3: Evaluation
    "2309.15217": "05_es2023_ragas",
    "2306.05685": "06_saad2023_ares",
    # Group 4: Advanced RAG
    "2401.15884": "07_yan2024_crag",
    "2312.10997": "08_asai2023_self_rag",
    "2410.12837": "09_survey2024_rag_comprehensive",
}


def download_papers(output_dir: str = "data/papers"):
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    client = arxiv.Client()

    for arxiv_id, filename in PAPERS.items():
        output_path = Path(output_dir) / f"{filename}.pdf"
        if output_path.exists():
            print(f"  already exists, skipping: {filename}")
            continue

        print(f"  downloading {arxiv_id}: {filename}...")
        search = arxiv.Search(id_list=[arxiv_id])
        paper = next(client.results(search))
        urlretrieve(paper.pdf_url, filename=f"{output_dir}/{filename}.pdf")
        time.sleep(1)  # be nice to arXiv API

    print(f"\ndone — {len(PAPERS)} papers in {output_dir}/")


if __name__ == "__main__":
    download_papers()
