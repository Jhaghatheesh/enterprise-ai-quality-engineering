
import httpx


OLLAMA_EMBEDDING_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "all-minilm"


def generate_embedding(text):
    """
    Convert text into a numerical embedding vector.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    try:
        response = httpx.post(
            OLLAMA_EMBEDDING_URL,
            json={
                "model": EMBEDDING_MODEL,
                "input": text
            },
            timeout=60.0
        )

        response.raise_for_status()

        result = response.json()
        embedding = result["embeddings"][0]

        if not embedding:
            raise RuntimeError("Empty embedding returned")

        return embedding

    except httpx.HTTPError as error:
        raise RuntimeError(
            f"Embedding generation failed: {error}"
        ) from error
