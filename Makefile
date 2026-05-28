PAPERS_DIR  := data/papers
TEXTS_DIR   := data/texts

PDFS    := $(wildcard $(PAPERS_DIR)/*.pdf)
TXTS    := $(patsubst $(PAPERS_DIR)/%.pdf, $(TEXTS_DIR)/%.txt, $(PDFS))

.PHONY: all texts clean

all: texts

texts: $(TXTS)

$(TEXTS_DIR)/%.txt: $(PAPERS_DIR)/%.pdf
	pdftotext $< $@

clean:
	rm -f $(TEXTS_DIR)/*.txt
