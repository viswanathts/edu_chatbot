from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain_community.llms import LlamaCpp
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QASystem:
    def __init__(self, customer_id, model_path="models/mistral-7b-instruct-v0.2.Q4_K_M.gguf"):
        self.customer_id = customer_id
        self.db_dir = f"customers/{customer_id}/vectordb"
        self.model_path = model_path
        self.qa_chain = None
        
    def load(self):
        """Load or create the QA chain"""
        logger.info(f"Loading QA system for customer: {self.customer_id}")
        
        try:
            # Load vector database
            embedding_model = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            
            db = Chroma(
                persist_directory=self.db_dir,
                embedding_function=embedding_model
            )
            
            retriever = db.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 4}
            )
            
            # Load LLM
            logger.info(f"Loading LLM from {self.model_path}")
            llm = LlamaCpp(
                model_path=self.model_path,
                temperature=0.1,
                max_tokens=512,
                top_p=1,
                n_ctx=2048,
                verbose=False
            )
            
            # Create QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=retriever,
                return_source_documents=True
            )
            
            logger.info("QA chain loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading QA chain: {e}")
            return False
    def get_retriever(self, sop_name=None, k=4):
        """Return a retriever filtered by sop_name if provided."""
        embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        db = Chroma(
            persist_directory=self.db_dir,
            embedding_function=embedding_model
        )
        search_kwargs = {"k": k}
        if sop_name:
            search_kwargs["filter"] = {"sop_name": sop_name}
        return db.as_retriever(
            search_type="similarity",
            search_kwargs=search_kwargs
        )
    def ask(self, question, sop_name=None):
        """Ask a question to the QA system, optionally filtering by SOP."""
        try:
            logger.info(f"Processing question: {question} (SOP: {sop_name})")
            retriever = self.get_retriever(sop_name=sop_name)
            llm = LlamaCpp(
                model_path=self.model_path,
                temperature=0.1,
                max_tokens=512,
                top_p=1,
                n_ctx=2048,
                verbose=False
            )
            qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=retriever,
                return_source_documents=True
            )
            result = qa_chain.invoke({"query": question})

            answer = result["result"]
            sources = [doc.metadata.get("source", "Unknown") for doc in result["source_documents"]]

            return {
                "answer": answer,
                "sources": sources
            }
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return {
                "answer": "Sorry, I encountered an error while processing your question.",
                "sources": []
            }