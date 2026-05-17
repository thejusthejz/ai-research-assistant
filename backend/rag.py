from langchain_text_splitters import CharacterTextSplitter

from langchain_community.vectorstores import Chroma

from langchain_community.embeddings import HuggingFaceEmbeddings


# Load embedding model
embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# Create vector database
def create_vector_store(text):

    splitter = CharacterTextSplitter(
        chunk_size=200,
        chunk_overlap=20
    )

    docs = splitter.create_documents([text])

    vectorstore = Chroma.from_documents(
        docs,
        embedding
    )

    return vectorstore