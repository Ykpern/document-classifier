import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

def tokens(text):
    return re.findall('\\w+', text.lower())

class NaiveBayes:

    def fit(self, examples):
        self.counts = {}
        self.docs = Counter()
        self.vocab = set()
        for label, text in examples:
            words = tokens(text)
            self.docs[label] += 1
            self.counts.setdefault(label, Counter()).update(words)
            self.vocab.update(words)
        if not self.docs:
            raise ValueError('Empty training set')
        return self

    def predict(self, text):
        scores = {}
        words = [w for w in tokens(text) if w in self.vocab]
        for label, counts in self.counts.items():
            total = sum(counts.values()) + max(1, len(self.vocab))
            scores[label] = math.log(self.docs[label] / sum(self.docs.values())) + sum((math.log((counts[w] + 1) / total) for w in words))
        return (max(scores, key=scores.get), scores)
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('training', type=Path)
    p.add_argument('text')
    a = p.parse_args()
    label, scores = NaiveBayes().fit(json.loads(a.training.read_text())).predict(a.text)
    print(json.dumps({'label': label, 'log_scores': scores}, indent=2))
