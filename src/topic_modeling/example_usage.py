"""
Example Usage Script

This script demonstrates how to use the topic modeling pipeline
with sample data.
"""

import os
import pandas as pd
from dotenv import load_dotenv
from google import genai

from embeddings import GeminiEmbedder
from main_pipeline import TopicModelingPipeline, run_full_pipeline
from config import EMBEDDING_CONFIG


def example_basic_usage():
    """
    Example 1: Basic usage with the convenience function.
    """
    print("=" * 60)
    print("Example 1: Basic Usage")
    print("=" * 60)
    
    # Load environment
    load_dotenv()
    
    # Initialize embedding model
    gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    embedding_model = GeminiEmbedder(
        client=gemini_client,
        model_name=EMBEDDING_CONFIG['gemini']['model_name'],
        task_type=EMBEDDING_CONFIG['gemini']['task_type']
    )
    
    # Sample documents
    documents = [
        "Machine learning is a subset of artificial intelligence.",
        "Deep learning uses neural networks with multiple layers.",
        "Natural language processing helps computers understand text.",
        "Computer vision enables machines to interpret visual information.",
        "Reinforcement learning trains agents through trial and error.",
        "Supervised learning requires labeled training data.",
        "Unsupervised learning finds patterns in unlabeled data.",
        "Transfer learning leverages pre-trained models for new tasks.",
        "Neural networks are inspired by biological neurons.",
        "Convolutional networks excel at image recognition tasks.",
        "Recurrent networks process sequential data effectively.",
        "Transformers have revolutionized natural language processing.",
        "Attention mechanisms help models focus on relevant information.",
        "GPT models generate human-like text.",
        "BERT provides bidirectional context understanding.",
    ]
    
    # Run pipeline
    pipeline = run_full_pipeline(
        documents=documents,
        embedding_model=embedding_model,
        output_dir="./outputs/example1",
        save_model=True,
        save_visualization=True
    )
    
    # Print results
    print(f"\nNumber of topics found: {len(set(pipeline.topics))}")
    print("\nTopic Information:")
    topic_info = pipeline.topic_model.get_topic_info()
    print(topic_info[['Topic', 'Count', 'Name']].head(10))
    
    return pipeline


def example_step_by_step():
    """
    Example 2: Step-by-step usage with custom configuration.
    """
    print("\n" + "=" * 60)
    print("Example 2: Step-by-Step with Custom Config")
    print("=" * 60)
    
    # Load environment
    load_dotenv()
    
    # Initialize embedding model
    gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    embedding_model = GeminiEmbedder(client=gemini_client)
    
    # Sample documents (more for better clustering)
    documents = [
        # AI/ML topics
        "Artificial intelligence mimics human cognitive functions.",
        "Machine learning algorithms learn from data patterns.",
        "Deep neural networks have multiple hidden layers.",
        "Supervised learning uses labeled training examples.",
        "Unsupervised learning discovers hidden patterns.",
        
        # Data Science topics
        "Data science combines statistics and programming.",
        "Exploratory data analysis reveals dataset characteristics.",
        "Feature engineering improves model performance.",
        "Cross-validation prevents model overfitting.",
        "Data visualization communicates insights effectively.",
        
        # Programming topics
        "Python is popular for data science projects.",
        "Version control tracks code changes over time.",
        "Unit tests ensure code correctness.",
        "Code refactoring improves software design.",
        "APIs enable software communication.",
        
        # Cloud Computing topics
        "Cloud computing provides on-demand resources.",
        "Distributed systems scale across multiple machines.",
        "Microservices architecture improves modularity.",
        "Container orchestration manages application deployment.",
        "Serverless computing abstracts infrastructure management.",
    ]
    
    # Custom configuration
    config_overrides = {
        'topic_model': {
            'umap': {
                'n_neighbors': 10,
                'n_components': 3,
            },
            'hdbscan': {
                'min_cluster_size': 3,  # Small for demo dataset
            }
        },
        'visualization': {
            'datamap': {
                'min_topic_size': 2,  # Small for demo dataset
                'width': 1000,
                'height': 800,
            }
        }
    }
    
    # Initialize pipeline
    pipeline = TopicModelingPipeline(
        embedding_model=embedding_model,
        config_overrides=config_overrides
    )
    
    # Build model
    print("\n1. Building topic model...")
    pipeline.build_model()
    
    # Fit to documents
    print("2. Fitting to documents...")
    topics, probs = pipeline.fit(documents)
    
    # Generate 2D embeddings
    print("3. Reducing embeddings for visualization...")
    reduced_embeddings = pipeline.reduce_embeddings_for_viz(documents)
    
    # Create visualization
    print("4. Creating visualization...")
    fig = pipeline.visualize(documents)
    
    # Save outputs
    os.makedirs("./outputs/example2", exist_ok=True)
    fig.savefig("./outputs/example2/topic_map.png", dpi=300, bbox_inches='tight')
    print("   Saved visualization to ./outputs/example2/topic_map.png")
    
    # Get and print topic summaries
    print("\n5. Topic Summaries:")
    unique_topics = sorted(set(topics))
    for topic_id in unique_topics:
        if topic_id != -1:  # Skip outlier topic
            info = pipeline.get_topic_summary(topic_id)
            print(f"\n   Topic {topic_id} ({info['count']} documents):")
            print(f"   Keywords: {info['keywords_str']}")
            print(f"   Example: {info['representative_docs'][0][:100]}...")
    
    return pipeline


def example_with_dataframe():
    """
    Example 3: Using the pipeline with a pandas DataFrame.
    """
    print("\n" + "=" * 60)
    print("Example 3: Working with DataFrames")
    print("=" * 60)
    
    # Load environment
    load_dotenv()
    
    # Create sample DataFrame
    data = {
        'id': range(1, 11),
        'text': [
            "Machine learning automates pattern recognition in data.",
            "Neural networks consist of interconnected processing nodes.",
            "Data preprocessing cleans and transforms raw data.",
            "Feature selection identifies the most relevant variables.",
            "Model evaluation measures predictive performance.",
            "Hyperparameter tuning optimizes model configuration.",
            "Ensemble methods combine multiple model predictions.",
            "Regularization prevents model overfitting issues.",
            "Gradient descent optimizes model parameters iteratively.",
            "Batch normalization stabilizes neural network training.",
        ],
        'category': ['ML'] * 10,
        'timestamp': pd.date_range('2024-01-01', periods=10, freq='D')
    }
    df = pd.DataFrame(data)
    
    print("\nDataFrame shape:", df.shape)
    print("\nFirst few rows:")
    print(df.head())
    
    # Initialize embedding model
    gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    embedding_model = GeminiEmbedder(client=gemini_client)
    
    # Initialize pipeline
    pipeline = TopicModelingPipeline(embedding_model)
    pipeline.build_model()
    
    # Fit to documents from DataFrame
    documents = df['text'].tolist()
    topics, probs = pipeline.fit(documents)
    
    # Add topics back to DataFrame
    df['topic'] = topics
    df['topic_prob'] = probs.max(axis=1)  # Maximum probability for assigned topic
    
    print("\nDataFrame with topics:")
    print(df[['id', 'text', 'topic', 'topic_prob']])
    
    # Save results
    os.makedirs("./outputs/example3", exist_ok=True)
    df.to_csv("./outputs/example3/documents_with_topics.csv", index=False)
    print("\nSaved results to ./outputs/example3/documents_with_topics.csv")
    
    return pipeline, df


def example_save_and_load():
    """
    Example 4: Saving and loading a trained model.
    """
    print("\n" + "=" * 60)
    print("Example 4: Save and Load Model")
    print("=" * 60)
    
    # Load environment
    load_dotenv()
    
    # Initialize embedding model
    gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    embedding_model = GeminiEmbedder(client=gemini_client)
    
    # Train a model
    documents = [
        "First document about machine learning.",
        "Second document about deep learning.",
        "Third document about neural networks.",
    ]
    
    pipeline = TopicModelingPipeline(embedding_model)
    pipeline.build_model()
    pipeline.fit(documents)
    
    # Save model
    model_path = "./outputs/example4/saved_model"
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    pipeline.save_model(model_path)
    print(f"\nModel saved to {model_path}")
    
    # Load model
    new_pipeline = TopicModelingPipeline(embedding_model)
    new_pipeline.load_model(model_path)
    print(f"Model loaded from {model_path}")
    
    # Use loaded model
    new_docs = ["A new document about AI."]
    new_topics, _ = new_pipeline.topic_model.transform(new_docs)
    print(f"\nPredicted topic for new document: {new_topics[0]}")
    
    return new_pipeline


if __name__ == "__main__":
    """
    Run all examples.
    
    Note: These examples use small datasets for demonstration.
    For real-world usage, you'll want larger datasets (100+ documents).
    """
    
    print("\n" + "=" * 60)
    print("TOPIC MODELING PIPELINE - EXAMPLES")
    print("=" * 60)
    
    # Check for API key
    load_dotenv()
    if not os.getenv("GEMINI_API_KEY"):
        print("\n⚠️  WARNING: GEMINI_API_KEY not found in environment variables!")
        print("Please create a .env file with your API key.")
        print("Example: GEMINI_API_KEY=your_key_here")
        exit(1)
    
    # Run examples
    try:
        # Example 1: Basic usage
        pipeline1 = example_basic_usage()
        
        # Example 2: Step-by-step
        pipeline2 = example_step_by_step()
        
        # Example 3: DataFrame usage
        pipeline3, df = example_with_dataframe()
        
        # Example 4: Save and load
        pipeline4 = example_save_and_load()
        
        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("Check the ./outputs/ directory for saved results.")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {str(e)}")
        import traceback
        traceback.print_exc()
