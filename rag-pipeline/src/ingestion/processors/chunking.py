def chunk_text(document: str, chunk_size: int = 100) -> list:
    """
    Splits the input document into smaller chunks of specified size.

    Args:
        document (str): The document to be chunked.
        chunk_size (int): The size of each chunk.

    Returns:
        list: A list of text chunks.
    """
    return [document[i:i + chunk_size] for i in range(0, len(document), chunk_size)]