"""Cosine similarity on tiny two-number vectors (arrows on paper)."""

from embeddings import cosine_similarity

right = [1, 0]
print(f"{cosine_similarity(right, [2, 0]):.3f}  same direction")
print(f"{cosine_similarity(right, [1, 1]):.3f}  a little apart")
print(f"{cosine_similarity(right, [0, 1]):.3f}  at a right angle")
print(f"{cosine_similarity(right, [-1, 0]):.3f}  opposite")
