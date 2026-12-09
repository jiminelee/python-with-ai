"""Which server are we talking to, and which models does it have?"""

from settings import AI_BASE_URL, client

print("Talking to:", AI_BASE_URL)
for model in client.models.list():
    print("-", model.id)
