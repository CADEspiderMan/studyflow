import math

def cosine_similarity(
        a : list[float],
        b : list[float]
) -> float:

    if len(a) != len(b):
        raise ValueError("向量维度不一致")

    dot_product = sum(x * y for x , y in zip(a , b))

    norm_a = math.sqrt(sum(x ** 2 for x in a))

    norm_b = math.sqrt(sum(y ** 2 for y in b))

    if norm_a == 0 or norm_b == 0:
        raise ValueError("不能计算零向量的余弦相似度")

    return dot_product / (norm_a * norm_b)

if __name__ == "__main__":
    print(cosine_similarity([1, 2], [2, 4]))

    print(cosine_similarity([1, 0], [0, 1]))

    print(cosine_similarity([1, 0], [-1, 0]))

