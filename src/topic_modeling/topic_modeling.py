"""
Topic Modeling Module

This module provides functions for building and configuring BERTopic models.
"""

from typing import Optional
import numpy as np

from bertopic import BERTopic
from bertopic.representation import MaximalMarginalRelevance, KeyBERTInspired, OpenAI
from bertopic.vectorizers import ClassTfidfTransformer
from sentence_transformers import SentenceTransformer
from hdbscan import HDBSCAN
from umap import UMAP
from sklearn.feature_extraction.text import CountVectorizer


def build_topic_model(
    embedding_model,
    n_neighbors: int = 15,
    n_components: int = 5,
    min_cluster_size: int = 15,
    min_dist: float = 0.0,
    metric: str = "cosine",
    random_state: int = 42,
    vectorizer_ngram_range: tuple = (1, 2),
    vectorizer_min_df: int = 2,
    representation_model=None,
    verbose: bool = True
) -> BERTopic:
    """
    Build a BERTopic model with specified parameters.
    
    Args:
        embedding_model: Model for generating document embeddings
        n_neighbors: Number of neighbors for UMAP (default: 15)
        n_components: Number of components for UMAP dimensionality reduction (default: 5)
        min_cluster_size: Minimum cluster size for HDBSCAN (default: 15)
        min_dist: Minimum distance for UMAP (default: 0.0)
        metric: Distance metric for UMAP (default: 'cosine')
        random_state: Random seed for reproducibility (default: 42)
        vectorizer_ngram_range: N-gram range for CountVectorizer (default: (1, 2))
        vectorizer_min_df: Minimum document frequency for CountVectorizer (default: 2)
        representation_model: Optional custom representation model
        verbose: Whether to print progress information (default: True)
        
    Returns:
        Configured BERTopic model instance
    """
    # UMAP dimensionality reduction
    umap_model = UMAP(
        n_neighbors=n_neighbors,
        n_components=n_components,
        min_dist=min_dist,
        metric=metric,
        random_state=random_state,
        verbose=verbose
    )
    
    # HDBSCAN clustering
    hdbscan_model = HDBSCAN(
        min_cluster_size=min_cluster_size,
        metric=metric,
        prediction_data=True
    )
    
    # Vectorization
    vectorizer_model = CountVectorizer(
        ngram_range=vectorizer_ngram_range,
        min_df=vectorizer_min_df,
        stop_words='english'
    )
    
    # TF-IDF transformation
    ctfidf_model = ClassTfidfTransformer()
    
    # Create BERTopic model
    topic_model = BERTopic(
        embedding_model=embedding_model,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        representation_model=representation_model,
        verbose=verbose,
        calculate_probabilities=True
    )
    
    return topic_model


def fit_topic_model(
    topic_model: BERTopic,
    documents: list,
    embeddings: Optional[np.ndarray] = None
) -> tuple:
    """
    Fit a BERTopic model to documents.
    
    Args:
        topic_model: BERTopic model instance
        documents: List of documents to fit
        embeddings: Optional pre-computed embeddings
        
    Returns:
        tuple: (topics, probabilities) where topics is a list of topic assignments
               and probabilities is an array of topic probabilities
    """
    topics, probs = topic_model.fit_transform(documents, embeddings)
    return topics, probs


def reduce_dimensionality(
    conversations: list,
    embedding_model,
    n_neighbors: int = 15,
    n_components: int = 2,
    min_dist: float = 0.15,
    metric: str = "cosine",
    random_state: int = 42
) -> np.ndarray:
    """
    Reduce dimensionality of conversation embeddings using UMAP for visualization.
    
    Args:
        conversations: List of conversation texts
        embedding_model: Model for generating embeddings
        n_neighbors: Number of neighbors for UMAP (default: 15)
        n_components: Number of output dimensions (default: 2 for 2D visualization)
        min_dist: Minimum distance for UMAP (default: 0.15)
        metric: Distance metric (default: 'cosine')
        random_state: Random seed for reproducibility (default: 42)
        
    Returns:
        numpy array of reduced embeddings with shape (n_conversations, n_components)
    """
    # Generate embeddings
    embeddings = embedding_model.encode(conversations, show_progress_bar=True)
    
    # Initialize UMAP for visualization
    umap_model = UMAP(
        n_neighbors=n_neighbors,
        n_components=n_components,
        min_dist=min_dist,
        metric=metric,
        random_state=random_state
    )
    
    # Fit and transform
    reduced_embeddings = umap_model.fit_transform(embeddings)
    
    return reduced_embeddings


def get_topic_info(topic_model: BERTopic, topic_id: int) -> dict:
    """
    Get detailed information about a specific topic.
    
    Args:
        topic_model: Fitted BERTopic model
        topic_id: ID of the topic to retrieve information for
        
    Returns:
        Dictionary containing:
            - keywords: List of (word, score) tuples
            - keywords_str: Comma-separated string of keywords
            - representative_docs: List of representative documents
            - count: Number of documents in the topic
    """
    topic_keywords = topic_model.get_topic(topic_id)
    keywords_str = ', '.join([word for word, _ in topic_keywords])
    
    representative_docs = topic_model.get_representative_docs(topic_id)
    
    # Get topic count
    topic_sizes = topic_model.get_topic_info()
    topic_count = topic_sizes[topic_sizes['Topic'] == topic_id]['Count'].values[0] if len(topic_sizes[topic_sizes['Topic'] == topic_id]) > 0 else 0
    
    return {
        'keywords': topic_keywords,
        'keywords_str': keywords_str,
        'representative_docs': representative_docs,
        'count': topic_count
    }
