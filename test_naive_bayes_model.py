from naive_bayes_model import NaiveBayes
m = NaiveBayes().fit([('finance', 'invoice payment bank'), ('finance', 'invoice money'), ('tech', 'server code api'), ('tech', 'python code')])
assert m.predict('invoice bank')[0] == 'finance'
assert m.predict('code server')[0] == 'tech'
print('2 checks passed')
