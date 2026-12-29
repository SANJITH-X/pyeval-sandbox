def chunk_list(items: list, size: int) -> list[list]:
    if size <= 0:
        raise ValueError("size must be positive")
    chunks = []
    for i in range(0, len(items) - 1, size):
        chunks.append(items[i : i + size])
    return chunks
