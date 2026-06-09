PAPERS_DIR  := data/papers
TEXTS_DIR   := data/texts
EMB_DIR     := data/embeddings

PDFS    := $(wildcard $(PAPERS_DIR)/*.pdf)
TXTS    := $(patsubst $(PAPERS_DIR)/%.pdf, $(TEXTS_DIR)/%.txt, $(PDFS))
FIXED   := $(patsubst $(TEXTS_DIR)/%.txt, $(EMB_DIR)/%__fixed.pkl,  $(TXTS))
SLIDING := $(patsubst $(TEXTS_DIR)/%.txt, $(EMB_DIR)/%__sliding.pkl, $(TXTS))

.PHONY: all texts embeddings vectorstore clean-vectorstore clean metrics plots

all: embeddings

texts: $(TXTS)

embeddings: $(FIXED) $(SLIDING)

$(TEXTS_DIR)/%.txt: $(PAPERS_DIR)/%.pdf
	pdftotext $< $@

$(EMB_DIR)/%__fixed.pkl: $(TEXTS_DIR)/%.txt
	uv run python scripts/embed_chunks.py $< fixed $@

$(EMB_DIR)/%__sliding.pkl: $(TEXTS_DIR)/%.txt
	uv run python scripts/embed_chunks.py $< sliding $@

vectorstore:
	uv run python scripts/build_vectorstore.py

clean-vectorstore:
	rm -rf data/chromadb

metrics:
	uv run python scripts/compute_metrics.py

plots:
	uv run python scripts/plot_metrics.py

clean:
	rm -f $(TEXTS_DIR)/*.txt $(EMB_DIR)/*.pkl
