"""
Main Pipeline Module

This module provides the main pipeline for running topic modeling analysis.
It integrates all components: embeddings, topic modeling, and visualization.
"""

import os
from typing import List, Optional, Tuple
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from umap import UMAP

# Import custom modules
from embeddings import GeminiEmbedder
from topic_modeling import (
    build_topic_model,
    fit_topic_model,
    reduce_dimensionality,
    get_topic_info
)
from visualization import visualize_document_datamap
from config import (
    EMBEDDING_CONFIG,
    TOPIC_MODEL_CONFIG,
    VISUALIZATION_CONFIG,
    RANDOM_SEED
)


class TopicModelingPipeline:
    """
    Main pipeline for topic modeling analysis.
    
    This class orchestrates the entire workflow from embedding generation
    to topic modeling and visualization.
    """
    
    def __init__(
        self,
        embedding_model,
        use_custom_config: bool = True,
        config_overrides: Optional[dict] = None
    ):
        """
        Initialize the pipeline.
        
        Args:
            embedding_model: Model for generating document embeddings
            use_custom_config: Whether to use configuration from config.py
            config_overrides: Optional dictionary to override default config values
        """
        self.embedding_model = embedding_model
        self.topic_model = None
        self.embeddings = None
        self.reduced_embeddings = None
        self.topics = None
        self.probs = None
        
        # Load configuration
        if use_custom_config:
            self.config = self._load_config(config_overrides)
        else:
            self.config = config_overrides or {}
    
    def _load_config(self, overrides: Optional[dict] = None) -> dict:
        """Load configuration with optional overrides."""
        config = {
            'topic_model': TOPIC_MODEL_CONFIG.copy(),
            'visualization': VISUALIZATION_CONFIG.copy(),
            'random_seed': RANDOM_SEED
        }
        
        if overrides:
            for key, value in overrides.items():
                if key in config and isinstance(config[key], dict):
                    config[key].update(value)
                else:
                    config[key] = value
        
        return config
    
    def build_model(self, **kwargs) -> None:
        """
        Build the topic model with configured parameters.
        
        Args:
            **kwargs: Optional keyword arguments to override config values
        """
        # Merge config with kwargs
        model_params = self.config.get('topic_model', {}).copy()
        
        # Extract nested configs
        umap_params = model_params.pop('umap', {})
        hdbscan_params = model_params.pop('hdbscan', {})
        vectorizer_params = model_params.pop('vectorizer', {})
        
        # Merge with kwargs
        umap_params.update(kwargs.get('umap', {}))
        hdbscan_params.update(kwargs.get('hdbscan', {}))
        vectorizer_params.update(kwargs.get('vectorizer', {}))
        
        # Build model
        self.topic_model = build_topic_model(
            embedding_model=self.embedding_model,
            n_neighbors=umap_params.get('n_neighbors', 15),
            n_components=umap_params.get('n_components', 5),
            min_cluster_size=hdbscan_params.get('min_cluster_size', 15),
            min_dist=umap_params.get('min_dist', 0.0),
            metric=umap_params.get('metric', 'cosine'),
            random_state=umap_params.get('random_state', RANDOM_SEED),
            vectorizer_ngram_range=vectorizer_params.get('ngram_range', (1, 2)),
            vectorizer_min_df=vectorizer_params.get('min_df', 2),
            verbose=model_params.get('verbose', True)
        )
        
        print("Topic model built successfully.")
    
    def fit(
        self,
        documents: List[str],
        precomputed_embeddings: Optional[np.ndarray] = None
    ) -> Tuple[List[int], np.ndarray]:
        """
        Fit the topic model to documents.
        
        Args:
            documents: List of documents to analyze
            precomputed_embeddings: Optional pre-computed embeddings
            
        Returns:
            Tuple of (topics, probabilities)
        """
        if self.topic_model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        print(f"Fitting topic model to {len(documents)} documents...")
        
        self.topics, self.probs = fit_topic_model(
            self.topic_model,
            documents,
            precomputed_embeddings
        )
        
        # Store embeddings if not provided
        if precomputed_embeddings is not None:
            self.embeddings = precomputed_embeddings
        else:
            # Try to extract embeddings from the fitted topic model, fallback to None
            try:
                self.embeddings = self.topic_model._extract_embeddings(documents, method="document")
            except Exception:
                self.embeddings = None
        
        print(f"Found {len(set(self.topics))} topics.")
        
        return self.topics, self.probs
    
    def reduce_embeddings_for_viz(
        self,
        documents: List[str],
        **kwargs
    ) -> np.ndarray:
        """
        Reduce embeddings to 2D for visualization.
        
        Args:
            documents: List of documents
            **kwargs: Optional parameters to override config
            
        Returns:
            2D reduced embeddings
        """
        viz_params = self.config.get('visualization', {}).get('umap_viz', {}).copy()
        viz_params.update(kwargs)
        
        print("Reducing embeddings to 2D for visualization...")

        # If we already have document embeddings computed during fit, reuse them.
        if self.embeddings is not None:
            umap_model = UMAP(
                n_neighbors=viz_params.get('n_neighbors', 15),
                n_components=viz_params.get('n_components', 2),
                min_dist=viz_params.get('min_dist', 0.15),
                metric=viz_params.get('metric', 'cosine'),
                random_state=viz_params.get('random_state', RANDOM_SEED)
            )
            self.reduced_embeddings = umap_model.fit_transform(self.embeddings)
        else:
            # Fallback to computing reduced embeddings from the embedding model
            self.reduced_embeddings = reduce_dimensionality(
                documents,
                self.embedding_model,
                n_neighbors=viz_params.get('n_neighbors', 15),
                n_components=viz_params.get('n_components', 2),
                min_dist=viz_params.get('min_dist', 0.15),
                metric=viz_params.get('metric', 'cosine'),
                random_state=viz_params.get('random_state', RANDOM_SEED)
            )
        
        return self.reduced_embeddings
    
    def visualize(
        self,
        documents: List[str],
        topics_to_show: Optional[List[int]] = None,
        **kwargs
    ):
        """
        Visualize the topic model results.
        
        Args:
            documents: List of documents
            topics_to_show: Optional list of specific topics to visualize
            **kwargs: Optional parameters to override config
            
        Returns:
            Matplotlib Figure object
        """
        if self.topic_model is None:
            raise ValueError("Model not fitted. Call fit() first.")
        
        # Get visualization config
        viz_config = self.config.get('visualization', {}).get('datamap', {}).copy()
        viz_config.update(kwargs)
        
        print("Creating visualization...")
        
        figure = visualize_document_datamap(
            self.topic_model,
            docs=documents,
            topics=topics_to_show,
            embeddings=self.embeddings,
            reduced_embeddings=self.reduced_embeddings,
            width=viz_config.get('width', 1200),
            height=viz_config.get('height', 750),
            interactive=viz_config.get('interactive', False),
            enable_search=viz_config.get('enable_search', False),
            topic_prefix=viz_config.get('topic_prefix', False),
            min_topic_size=viz_config.get('min_topic_size', 50)
        )
        
        return figure
    
    def get_topic_summary(self, topic_id: int) -> dict:
        """
        Get summary information for a specific topic.
        
        Args:
            topic_id: ID of the topic
            
        Returns:
            Dictionary with topic information
        """
        if self.topic_model is None:
            raise ValueError("Model not fitted. Call fit() first.")
        
        return get_topic_info(self.topic_model, topic_id)
    
    def save_model(self, filepath: str) -> None:
        """
        Save the topic model to disk.
        
        Args:
            filepath: Path where to save the model
        """
        if self.topic_model is None:
            raise ValueError("No model to save. Call build_model() and fit() first.")

        # Save topic model
        try:
            # Use BERTopic's save API (avoid unexpected kwargs)
            self.topic_model.save(filepath)
        except TypeError:
            # Fallback if signature differs
            self.topic_model.save(filepath)

        # Save raw embeddings (if available)
        try:
            if self.embeddings is not None:
                emb_path = f"{filepath}_embeddings.npy"
                np.save(emb_path, self.embeddings)
                print(f"Embeddings saved to {emb_path}")
            if self.reduced_embeddings is not None:
                red_path = f"{filepath}_reduced_embeddings.npy"
                np.save(red_path, self.reduced_embeddings)
                print(f"Reduced embeddings saved to {red_path}")
        except Exception as e:
            print(f"Warning: failed to save embeddings: {e}")

        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """
        Load a topic model from disk.
        
        Args:
            filepath: Path to the saved model
        """
        from bertopic import BERTopic

        self.topic_model = BERTopic.load(filepath)

        # Attempt to load saved embeddings if present
        emb_path = f"{filepath}_embeddings.npy"
        red_path = f"{filepath}_reduced_embeddings.npy"
        try:
            if os.path.exists(emb_path):
                self.embeddings = np.load(emb_path, allow_pickle=False)
                print(f"Embeddings loaded from {emb_path}")
            if os.path.exists(red_path):
                self.reduced_embeddings = np.load(red_path, allow_pickle=False)
                print(f"Reduced embeddings loaded from {red_path}")
        except Exception as e:
            print(f"Warning: failed to load embeddings: {e}")

        print(f"Model loaded from {filepath}")


def run_full_pipeline(
    documents: List[str],
    embedding_model,
    output_dir: str = "./outputs",
    save_model: bool = True,
    save_visualization: bool = True,
    **kwargs
) -> TopicModelingPipeline:
    """
    Run the complete topic modeling pipeline.
) -> TopicModelingPipeline:
    documents: Optional[List[str]] = None,
    embedding_model=None,
    output_dir: str = "./outputs",
    save_model: bool = True,
    save_visualization: bool = True,
    embeddings_npy: Optional[str] = None,
    embeddings_csv: Optional[str] = None,
    documents_csv: Optional[str] = None,
    documents_col: Optional[str] = None,
    **kwargs
    ) -> TopicModelingPipeline:
        save_visualization: Whether to save the visualization
        **kwargs: Additional arguments to pass to pipeline
        
    Returns:
        Fitted TopicModelingPipeline instance
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize pipeline
    pipeline = TopicModelingPipeline(embedding_model)
    
    # Build model
    pipeline.build_model(**kwargs)

    # Compute document embeddings once (reuse for fitting and saving)
    try:
        embeddings = embedding_model.encode(documents, show_progress_bar=False)
    except Exception:
        embeddings = None

    # Fit model (pass precomputed embeddings if available)
    topics, probs = pipeline.fit(documents, precomputed_embeddings=embeddings)

    # Generate 2D embeddings for visualization (will reuse pipeline.embeddings when present)
    reduced_embeddings = pipeline.reduce_embeddings_for_viz(documents)
    
    # Create visualization
    fig = pipeline.visualize(documents)
    
    # Save outputs
    if save_model:
        model_path = os.path.join(output_dir, "topic_model")
        pipeline.save_model(model_path)
    
    if save_visualization:
        fig_path = os.path.join(output_dir, "topic_visualization.png")
        fig.savefig(fig_path, dpi=300, bbox_inches='tight')
        print(f"Visualization saved to {fig_path}")
    
    # Save topic info
    topic_info = pipeline.topic_model.get_topic_info()
    info_path = os.path.join(output_dir, "topic_info.csv")
    topic_info.to_csv(info_path, index=False)
    print(f"Topic info saved to {info_path}")
    
    return pipeline


# Example usage
if __name__ == "__main__":
    # Load environment variables
    load_dotenv()
    
    # Example: Initialize Gemini embedder
    from google import genai
    
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
    
    gemini_client = genai.Client(api_key=gemini_api_key)
    embedding_model = GeminiEmbedder(
        client=gemini_client,
        model_name=EMBEDDING_CONFIG['gemini']['model_name'],
        task_type=EMBEDDING_CONFIG['gemini']['task_type']
    )
    
    # Example documents
    example_docs = [
        "Machine learning is a subset of artificial intelligence.",
        "Deep learning uses neural networks with multiple layers.",
        "Natural language processing helps computers understand text.",
        # Add more documents...
    ]
    
    # Run pipeline
    print("Starting topic modeling pipeline...")
    pipeline = run_full_pipeline(
        documents=example_docs,
        embedding_model=embedding_model,
        output_dir="./outputs"
    )
    
    print("\nPipeline completed successfully!")
    print(f"Number of topics found: {len(set(pipeline.topics))}")
