import spacy

class EntityExtractor:
    def __init__(self, model="en_core_web_sm"):
        # We assume the model is installed. 
        # If not, we might need to download it in setup.
        try:
            self.nlp = spacy.load(model)
        except OSError:
            from spacy.cli import download
            download(model)
            self.nlp = spacy.load(model)

    def extract(self, text: str):
        doc = self.nlp(text)
        entities = []
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_
            })
        return entities
