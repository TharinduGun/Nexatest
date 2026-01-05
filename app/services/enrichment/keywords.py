import yake

class KeywordExtractor:
    def __init__(self, lan="en", n=3, dedupLim=0.9, top=10, features=None):
        self.kw_extractor = yake.KeywordExtractor(
            lan=lan, 
            n=n, 
            dedupLim=dedupLim, 
            top=top, 
            features=features
        )

    def extract(self, text: str):
        keywords = self.kw_extractor.extract_keywords(text)
        # Returns list of tuples (keyword, score)
        # Lower score = more relevant
        return [{"text": kw, "score": score} for kw, score in keywords]
