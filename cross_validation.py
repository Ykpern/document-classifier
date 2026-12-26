"""Leave-one-out classifier validation with accuracy per label."""

from naive_bayes_model import NaiveBayes

def analyze(data):
    rows=data["training"]
    if len(rows)<2: raise ValueError("At least two training rows required")
    predictions=[]
    for i,(label,text) in enumerate(rows):
        model=NaiveBayes()
        training=[r for j,r in enumerate(rows) if j!=i]
        model.fit(training)
        predicted,_=model.predict(text)
        predictions.append({"expected":label,"predicted":predicted,"correct":predicted==label})
    labels=sorted(set(r[0] for r in rows))
    per_label={label:sum(x["correct"] for x in predictions if x["expected"]==label)/sum(x["expected"]==label for x in predictions) for label in labels}
    return {"folds":len(rows),"accuracy":sum(x["correct"] for x in predictions)/len(rows),"per_label_accuracy":per_label,"predictions":predictions}
