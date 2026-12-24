"""Only four confusion counts reach Python. Precision, recall and F1 are macro averages."""
from time import perf_counter


def metrics(matrix):
    total = sum(map(sum, matrix))
    if not total:
        raise ValueError("No evaluation rows")
    scores = {}
    for i, name in enumerate(["negative", "positive"]):
        tp = matrix[i][i]
        predicted = matrix[0][i] + matrix[1][i]
        support = sum(matrix[i])
        p = tp / predicted if predicted else 0
        r = tp / support if support else 0
        scores[name] = dict(precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0, support=support)
    return dict(n=total, accuracy=(matrix[0][0]+matrix[1][1])/total, matrix=matrix,
                per_class=scores, **{k: (scores["negative"][k]+scores["positive"][k])/2
                                     for k in ("precision", "recall", "f1")})


def evaluate(df, predict):
    start = perf_counter()
    counts = predict(df).groupBy("label", "prediction").count().collect()
    seconds = perf_counter() - start
    matrix = [[0, 0], [0, 0]]
    for row in counts:
        matrix[int(row.label)][int(row.prediction)] = row["count"]
    result = metrics(matrix)
    return dict(**result, predict_s=seconds, rows_s=result["n"]/seconds)
