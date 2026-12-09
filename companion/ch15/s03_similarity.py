"""Which sentence is closest in meaning to the question?"""

from embeddings import cosine_similarity, embed

question = "Can I keep my book for longer?"
sentences = [
    "You can renew most items twice online.",
    "Story Time is for children ages 2 to 5.",
    "The network name is WillowCreek-Guest.",
    "Library cards must be renewed every three years.",
]

question_vector = embed([question], "query")[0]
sentence_vectors = embed(sentences, "document")

scored = []
for sentence, vector in zip(sentences, sentence_vectors):
    scored.append((cosine_similarity(question_vector, vector), sentence))

for score, sentence in sorted(scored, reverse=True):
    print(f"{score:.3f}  {sentence}")
