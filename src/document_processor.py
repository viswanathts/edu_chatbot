from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
    UnstructuredPowerPointLoader,
    DirectoryLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self, customer_id):
        self.customer_id = customer_id
        self.docs_dir = f"customers/{customer_id}/documents"
        self.db_dir = f"customers/{customer_id}/vectordb"
        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
    def load_documents(self):
        """Load documents from customer directory"""
        if not os.path.exists(self.docs_dir):
            logger.error(f"Documents directory not found: {self.docs_dir}")
            return []
            
        logger.info(f"Loading documents from {self.docs_dir}")
        
        # Configure loaders for different file types
        loaders = {
            ".pdf": DirectoryLoader(self.docs_dir, glob="**/*.pdf", loader_cls=PyPDFLoader),
            ".docx": DirectoryLoader(self.docs_dir, glob="**/*.docx", loader_cls=Docx2txtLoader),
            ".txt": DirectoryLoader(self.docs_dir, glob="**/*.txt", loader_cls=TextLoader),
            ".pptx": DirectoryLoader(self.docs_dir, glob="**/*.pptx", loader_cls=UnstructuredPowerPointLoader),
        }
        
        # Load all documents
        all_documents = []
        # start
        import os

        for file_type, loader in loaders.items():
            try:
                logger.info(f"Loading {file_type} files...")
                documents = loader.load()
                logger.info(f"Loaded {len(documents)} {file_type} files")
                # Add SOP metadata to each document
                for doc in documents:
                    # Example: use filename as SOP name
                    sop_name = os.path.splitext(os.path.basename(getattr(doc, 'file_path', 'unknown')))[0]
                    doc.metadata = doc.metadata or {}
                    doc.metadata["sop_name"] = sop_name
                all_documents.extend(documents)
            except Exception as e:
                logger.error(f"Error loading {file_type} files: {e}")
        # end        
        return all_documents
    
    def process_documents(self):
        """Process documents and create vector store"""
        documents = self.load_documents()
        
        if not documents:
            logger.warning("No documents were loaded. Please check document directory.")
            return False
            
        logger.info(f"Processing {len(documents)} documents...")
        
        # Split documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks = text_splitter.split_documents(documents)
        logger.info(f"Split into {len(chunks)} chunks")
        
        # Create vector store
        logger.info(f"Creating vector database at {self.db_dir}")
        try:
            db = Chroma.from_documents(
                documents=chunks,
                embedding=self.embedding_model,
                persist_directory=self.db_dir
            )
            db.persist()
            logger.info("Vector database created successfully")
            return True
        except Exception as e:
            logger.error(f"Error creating vector database: {e}")
            return False