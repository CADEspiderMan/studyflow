def split_text(
        text : str,
        chunk_size : int = 300,
        chunk_overlap : int = 50
) -> list[str]:

    if chunk_size <= 0:
      raise ValueError("chunk_size必须大于0")

    if not 0 <= chunk_overlap < chunk_size:
      raise ValueError("chunk_overlap参数不合理")

    if not text.strip():
      return []

    chunks = []

    step = chunk_size - chunk_overlap

    for start in range(0 , len(text) , step):
      end = start + chunk_size

      chunk = text[start : end]

      chunks.append(chunk)

      if end >= len(text):
         break

    
    return chunks