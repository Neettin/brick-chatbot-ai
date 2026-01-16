import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# Load the model globally so it doesn't reload every time the function is called
model = SentenceTransformer("all-MiniLM-L6-v2")

def build_index(texts):
    if not texts:
        return None
        
    # Generate embeddings
    embeddings = model.encode(texts)
    
    # Convert to float32 (required by FAISS)
    embeddings = np.array(embeddings).astype("float32")
    
    # Initialize the index using the dimension of the model (384 for MiniLM)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    
    # Add vectors to the index
    index.add(embeddings)
    return index