from langchain_text_splitters import  RecursiveCharacterTextSplitter

def text_splitter(text : str,
                  chunk_size : int =500,
                  chunk_overlap :int = 80) ->list[str]:
     """
    Split text into semantically coherent chunks
    using LangChain RecursiveCharacterTextSplitter.
    """
     if not text.strip():
          return
     splitter = RecursiveCharacterTextSplitter(
          chunk_size = chunk_size,
          chunk_overlap = chunk_overlap,
          separators=["\n\n", "\n", ". ", " ", ""],
          length_function = len,
          keep_separator = True
     ) 

     return splitter.split_text(text)