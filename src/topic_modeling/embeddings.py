"""
Embedding Models Module

This module provides custom embedder classes for use with BERTopic.
"""

import time
import numpy as np
from bertopic.backend import BaseEmbedder


class GeminiEmbedder(BaseEmbedder):
    """
    Custom embedder for Google Gemini embedding models.
    
    This class implements batch embedding functionality for efficient
    processing of large document collections.
    
    Attributes:
        client: Google GenAI client instance
        model_name: Name of the Gemini embedding model
        task_type: Type of embedding task (e.g., 'CLUSTERING', 'RETRIEVAL_QUERY')
    """
    
    def __init__(
        self, 
        client, 
        model_name: str = "gemini-embedding-001", 
        task_type: str = "CLUSTERING"
    ):
        """
        Initialize the GeminiEmbedder.
        
        Args:
            client: Google GenAI client instance
            model_name: Name of the embedding model to use
            task_type: Task type for embeddings (default: 'CLUSTERING')
        """
        self.client = client
        self.model_name = model_name
        self.task_type = task_type
    
    def embed(self, documents: list, verbose: bool = False) -> np.ndarray:
        """
        Batch embed documents using the Gemini model.
        
        Processes documents in batches of 100 to respect API limits.
        Includes a 1-second delay between batches to avoid rate limiting.
        
        Args:
            documents: List of documents to embed
            verbose: Whether to print progress information
            
        Returns:
            numpy array of embeddings with shape (n_documents, embedding_dim)
        """
        if verbose:
            print(f"Batch embedding {len(documents)} documents using {self.model_name}...")
        
        embeddings = []
        batch_size = 100
        
        for idx in range(0, len(documents), batch_size):
            batch = documents[idx:idx + batch_size]
            
            response = self.client.models.embed_content(
                model=self.model_name,
                contents=batch,
                config={
                    'task_type': self.task_type,
                }
            )
            
            embeddings.extend([emb.values for emb in response.embeddings])
            
            if verbose:
                processed = min(idx + batch_size, len(documents))
                print(f"Processed {processed}/{len(documents)} documents", end='\r', flush=True)
            
            # Rate limiting delay
            time.sleep(1)
        
        if verbose:
            print()  # New line after progress
            
        return np.array(embeddings)

    def encode(self, documents: list, show_progress_bar: bool = False) -> np.ndarray:
        """
        Encode documents using the Gemini model.
        
        This method provides compatibility with sentence-transformers interface.
        
        Args:
            documents: List of documents to encode
            show_progress_bar: Whether to show progress information
            
        Returns:
            numpy array of embeddings
        """
        if show_progress_bar:
            print(f"Encoding {len(documents)} documents with {self.model_name}...")
        
        embeddings = self.embed(documents, verbose=show_progress_bar)
        
        if show_progress_bar:
            print("Encoding complete.")
        
        return embeddings
