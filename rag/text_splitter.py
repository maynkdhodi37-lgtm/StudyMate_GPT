from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE= 1000
CHUNK_OVERLAP = 200

def create_text_splitter():

    return RecursiveCharacterTextSplitter(
        chunk_size = CHUNK_SIZE,
        chunk_overlap = CHUNK_OVERLAP ,
        separators = ["\n\n","\n",". "," ",""],

        length_function = len,
    )
def split_text(text):
    if not text:
        return []
    
    splitter = create_text_splitter()

    chunks = splitter.split_text(text)

    return chunks

def create_chunk(text):
    chunks = split_text(text)

    formatted_chunks = []

    for index , chunk in enumerate(chunks):
        formatted_chunks.append(
            {
                "chunk_id":index + 1,
                "text" : chunk
            }
        )

    return formatted_chunks

def create_page_chunks(pages):
    """
     Create chunks while preserving PDF page numbers.

    pages format:
    [
     {
       "page": 1,
       "text" : "..."
     },
     {
      "page": 2,
      "text" : "..."
    }
    ]
 
   """
    if not pages:
        return []

    spliter = create_text_splitter()

    formatted_chunks = []

    chunk_id = 1

    for page_data in pages:
        page_number = page_data["page"]
        page_text = page_data.get("text","")

        if not page_text.strip():
            continue

        page_chunks = spliter.split_text(page_text)

        for chunk in page_chunks:
            formatted_chunks.append(
                {
                    "chunk_id" : chunk_id,
                    "page" : page_number,
                    "text" : chunk
                }
            )

            chunk_id += 1

    return formatted_chunks