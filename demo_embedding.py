from sentence_transformers import SentenceTransformer
from app.utils.vector_search import search_top_k

model = SentenceTransformer(        #加载预训练模型
    "BAAI/bge-small-zh-v1.5",
    device="cpu"    #使用 CPU 进行计算
)

texts = [
    "FastAPI 使用依赖注入管理服务对象",
    "PostgreSQL 支持数据库事务和回滚",
    "Python 使用 async 和 await 实现异步编程",
    "健身训练需要合理安排休息时间",
    "英语学习需要积累词汇和练习听力"
]

embeddings = model.encode(
    texts,
    normalize_embeddings=True
)

print(embeddings.shape)

documents = []

for text , embedding in zip(texts , embeddings):

    documents.append(
        {
            "text" : text,
            "embedding" : embedding.tolist()        #将 NumPy 数组转换为 Python 列表
        }
    )


query = "FastAPI 如何管理依赖对象？"

instruction = "为这个句子生成表示以用于检索相关文章："

query_embedding = model.encode(
    instruction + query,
    normalize_embeddings=True
).tolist()

results = search_top_k(
    query_embedding,
    documents,
    k=2,
    min_score = 0.6
)

for item in results:
    print(item["text"])
    print(item["score"])
