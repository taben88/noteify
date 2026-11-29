trans_model = "turbo"
kw_model = "llama3.2:3b"
sum_model = "gemma3:4b"

# Az Ollama alapértelmezett kontextusa kicsi (2048-4096 token), ami egy 3000 szavas
# magyar leiratnál csendben levágná a szöveg elejét. A magyar szöveg szavanként
# kb. 2-3 token, ezért bőven hagyunk helyet.
NUM_CTX: int = 16384
