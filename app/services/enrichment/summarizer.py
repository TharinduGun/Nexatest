import spacy
import pytextrank

class Summarizer:
    def __init__(self, model="en_core_web_sm"):
        # Load spaCy model and add TextRank
        try:
            self.nlp = spacy.load(model)
        except OSError:
            from spacy.cli import download
            download(model)
            self.nlp = spacy.load(model)
            
        self.nlp.add_pipe("textrank")

    def summarize(self, text: str, limit_sentences=5):
        doc = self.nlp(text)
        # Check if text is too short
        if len(list(doc.sents)) < limit_sentences:
            return text
            
        summary_sentences = []
        for sent in doc._.textrank.summary(limit_sentences=limit_sentences):
            summary_sentences.append(sent.text)
            
        return " ".join(summary_sentences)
