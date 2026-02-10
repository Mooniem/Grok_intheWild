"""
Configuration Module

This module contains all configuration parameters for the topic modeling pipeline.
Modify these values to customize the behavior of your topic model.
"""

EMBEDDING_CONFIG = {
    # Gemini Embedding Model
    'gemini': {
        'model_name': 'gemini-embedding-001',
        'task_type': 'CLUSTERING',
        'batch_size': 100,
        'rate_limit_delay': 1.0,  # seconds between batches
    },
    
    # Sentence Transformer (alternative)
    'sentence_transformer': {
        'model_name': 'all-MiniLM-L6-v2',
    }
}

TOPIC_MODEL_CONFIG = {
    # UMAP parameters for topic modeling
    'umap': {
        'n_neighbors': 15,
        'n_components': 5,
        'min_dist': 0.0,
        'metric': 'cosine',
        'random_state': 42,
    },
    
    # HDBSCAN clustering parameters
    'hdbscan': {
        'min_cluster_size': 15,
        'metric': 'cosine',
        'prediction_data': True,
    },
    
    # CountVectorizer parameters
    'vectorizer': {
        'ngram_range': (1, 2),
        'min_df': 2,
        'stop_words': 'english',
    },
    
    # General settings
    'verbose': True,
    'calculate_probabilities': True,
}


VISUALIZATION_CONFIG = {
    # UMAP parameters for 2D visualization
    'umap_viz': {
        'n_neighbors': 15,
        'n_components': 2,
        'min_dist': 0.15,
        'metric': 'cosine',
        'random_state': 42,
    },
    
    # DataMapPlot parameters
    'datamap': {
        'width': 1200,
        'height': 750,
        'interactive': False,
        'enable_search': False,
        'topic_prefix': False,
        'min_topic_size': 50,  # Minimum documents for a topic to be labeled
    },
    
    # Static plot styling
    'static_plot': {
        'dpi': 100,
        'label_linespacing': 1.25,
        'label_over_points': True,
        'point_size': 2,
        'color_label_text': False,
        'dynamic_label_size': True,
        'max_font_size': 16,
        'min_font_size': 9,
        'dynamic_label_size_scaling_factor': 0.5,
    },
    
    # Color scheme
    'colors': {
        'unlabelled': [0.7, 0.7, 0.7, 1.0],  # Light grey RGBA
    }
}


# ============================================================================
# LLM CONFIGURATION (for topic summaries)
# ============================================================================

LLM_CONFIG = {
    # Together AI models
    'together': {
        'caption_model': 'google/gemma-3n-E4B-it',
        'summary_model': 'google/gemma-3n-E4B-it',
    },
    
    # Gemini models
    'gemini': {
        'summary_model': 'gemini-2.5-flash',
        'pro_model': 'gemini-2.5-pro',
    },
    
    # Summary settings
    'summary': {
        'num_sample_docs': 5,  # Number of sample documents to include in prompt
        'num_keywords': 10,    # Number of keywords to include in prompt
    }
}


# ============================================================================
# FILE PATHS
# ============================================================================

PATHS = {
    'data': './data',
    'models': './models',
    'outputs': './outputs',
    'figures': './outputs/figures',
}



RANDOM_SEED = 42
