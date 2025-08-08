from langchain_text_splitters import RecursiveCharacterTextSplitter



def chunk_text(text, chunk_size=600, chunk_overlap=200):
    """
    Split text into chunks for processing
    
    Args:
        text (str): The text to chunk
        chunk_size (int): Size of each chunk
        chunk_overlap (int): Overlap between chunks
        
    Returns:
        List[str]: List of text chunks
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    splits= splitter.create_documents([text])
    return [doc.page_content for doc in splits]


