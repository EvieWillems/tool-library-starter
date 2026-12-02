import math


def dot_product(a, b):
    total = 0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total


def magnitude(vector):
    return math.sqrt(dot_product(vector, vector))


def cosine_similarity(a, b):
    return dot_product(a, b) / (magnitude(a) * magnitude(b))


print(cosine_similarity([3, 4], [6, 8]))  # 1.0 (same direction)
print(cosine_similarity([3, 4], [4, -3]))  # 0.0 (right angle)