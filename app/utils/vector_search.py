from app.utils.vector_utils import cosine_similarity

documents = [
    {
        "text": "FastAPI 接口开发",
        "embedding": [0.9, 0.8, 0.1]
    },
    {
        "text": "PostgreSQL 数据库",
        "embedding": [0.7, 0.6, 0.3]
    },
    {
        "text": "健身训练计划",
        "embedding": [0.1, 0.2, 0.9]
    }
]

query_embedding = [0.8, 0.9, 0.1]

def search_top_k(
        query_embedding : list[float],
        documents : list[dict],
        k : int = 2,
        min_score : float = -1
) -> list[dict]:

    if k <= 0 :
        raise ValueError("k必须大于0")

    results = []

    for doc in documents:   #每次取出一篇文档

        score = cosine_similarity(
            query_embedding,
            doc["embedding"]
        )   #比较两个向量的方向，方向越接近，分数越高

        if score < min_score:
            continue
        results.append(
            {
                "text" : doc["text"],
                "score" : score
            }
        )

    results.sort(
        key = lambda item : item["score"],
        reverse = True  #让高分排在前面
    )

    return results[:k]  #取列表开头的 k 条

if __name__ == "__main__":
    print(search_top_k(query_embedding, documents, k=2))