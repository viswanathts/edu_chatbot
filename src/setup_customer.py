import os
import argparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_customer(customer_id):
    """Set up directory structure for a new customer"""
    if not customer_id or not customer_id.strip():
        logger.error("Customer ID cannot be empty")
        return False
    
    # Create customer directories
    customer_dir = f"customers/{customer_id}"
    docs_dir = f"{customer_dir}/documents"
    vector_dir = f"{customer_dir}/vectordb"
    
    try:
        # Create main customer directory if not exists
        if not os.path.exists(customer_dir):
            os.makedirs(customer_dir)
            logger.info(f"Created customer directory: {customer_dir}")
        
        # Create documents directory if not exists
        if not os.path.exists(docs_dir):
            os.makedirs(docs_dir)
            logger.info(f"Created documents directory: {docs_dir}")
            
            # Create a sample README file
            with open(f"{docs_dir}/README.txt", "w") as f:
                f.write(f"# Document Directory for Customer: {customer_id}\n\n"
                       f"Place all educational materials in this directory.\n"
                       f"Supported formats: PDF, DOCX, TXT, PPTX\n")
        
        # Create vector database directory if not exists
        if not os.path.exists(vector_dir):
            os.makedirs(vector_dir)
            logger.info(f"Created vector database directory: {vector_dir}")
        
        logger.info(f"Customer {customer_id} setup completed successfully")
        return True
    
    except Exception as e:
        logger.error(f"Error setting up customer {customer_id}: {e}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Set up a new customer")
    parser.add_argument("customer_id", help="ID for the new customer")
    args = parser.parse_args()
    
    setup_customer(args.customer_id)