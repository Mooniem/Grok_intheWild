# Topic Modeling Pipeline

A modular, reproducible pipeline for topic modeling using BERTopic with custom embeddings and visualization.

## 📁 Project Structure

```
.
├── embeddings.py           # Custom embedder classes (e.g., GeminiEmbedder)
├── topic_modeling.py       # Topic model building and fitting functions
├── visualization.py        # Visualization functions for topic models
├── config.py              # Centralized configuration parameters
├── main_pipeline.py       # Main pipeline orchestration
├── requirements.txt       # Python dependencies
├── prompts.py            # LLM prompts (you need to provide this)
└── README.md             # This file
```

## 🚀 Installation

1. **Clone or download this repository**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   TOGETHER_API_KEY=your_together_api_key_here  # Optional
   OPENAI_API_KEY=your_openai_api_key_here      # Optional
   ```

## 📖 Usage

### Quick Start

```python
from main_pipeline import run_full_pipeline
from embeddings import GeminiEmbedder
from google import genai
import os

# Initialize embedding model
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
embedding_model = GeminiEmbedder(client=gemini_client)

# Your documents
documents = [
    "Machine learning is transforming industries.",
    "Deep learning requires large datasets.",
    # ... more documents
]

# Run the full pipeline
pipeline = run_full_pipeline(
    documents=documents,
    embedding_model=embedding_model,
    output_dir="./outputs"
)
```

### Step-by-Step Usage

```python
from main_pipeline import TopicModelingPipeline
from embeddings import GeminiEmbedder
from google import genai
import os

# 1. Initialize embedding model
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
embedding_model = GeminiEmbedder(client=gemini_client)

# 2. Create pipeline
pipeline = TopicModelingPipeline(embedding_model)

# 3. Build topic model
pipeline.build_model()

# 4. Fit to documents
topics, probs = pipeline.fit(documents)

# 5. Create 2D embeddings for visualization
reduced_embeddings = pipeline.reduce_embeddings_for_viz(documents)

# 6. Visualize
fig = pipeline.visualize(documents)
fig.savefig("topic_map.png", dpi=300, bbox_inches='tight')

# 7. Get topic information
topic_info = pipeline.get_topic_summary(topic_id=0)
print(topic_info['keywords_str'])
```

### Custom Configuration

You can customize the pipeline by modifying `config.py` or passing overrides:

```python
# Option 1: Modify config.py directly

# Option 2: Pass config overrides
config_overrides = {
    'topic_model': {
        'umap': {
            'n_neighbors': 10,
            'n_components': 3
        },
        'hdbscan': {
            'min_cluster_size': 20
        }
    },
    'visualization': {
        'datamap': {
            'min_topic_size': 100,
            'interactive': True
        }
    }
}

pipeline = TopicModelingPipeline(
    embedding_model=embedding_model,
    config_overrides=config_overrides
)
```

## 🔧 Module Descriptions

### `embeddings.py`
Contains custom embedder classes that implement the BERTopic `BaseEmbedder` interface.

- **GeminiEmbedder**: Uses Google's Gemini API for embeddings
  - Batch processing (100 documents per batch)
  - Rate limiting (1 second delay between batches)
  - Compatible with BERTopic's interface

### `topic_modeling.py`
Functions for building and fitting topic models.

Key functions:
- `build_topic_model()`: Configure and create a BERTopic model
- `fit_topic_model()`: Fit model to documents
- `reduce_dimensionality()`: Reduce embeddings to 2D for visualization
- `get_topic_info()`: Extract detailed information about a topic

### `visualization.py`
Visualization functions using DataMapPlot.

Key functions:
- `visualize_document_datamap()`: Create 2D scatter plot of documents colored by topic
  - Filters small topics (< min_topic_size documents)
  - Labels unlabelled points in grey
  - Supports both static and interactive plots

### `config.py`
Centralized configuration for all pipeline parameters.

Sections:
- **EMBEDDING_CONFIG**: Embedding model settings
- **TOPIC_MODEL_CONFIG**: UMAP, HDBSCAN, vectorizer parameters
- **VISUALIZATION_CONFIG**: Plot dimensions, styling, UMAP viz settings
- **LLM_CONFIG**: Settings for topic summary generation (if using)
- **PATHS**: File path configurations
- **RANDOM_SEED**: For reproducibility

### `main_pipeline.py`
Main orchestration class and convenience functions.

- **TopicModelingPipeline**: Main class that ties everything together
- **run_full_pipeline()**: Convenience function to run entire workflow

## 📊 Key Parameters

### Topic Model Configuration

```python
# UMAP (dimensionality reduction)
n_neighbors = 15        # Local vs global structure (5-50)
n_components = 5        # Dimensions for clustering (5-20)
min_dist = 0.0         # Point spacing (0.0-0.5)

# HDBSCAN (clustering)
min_cluster_size = 15  # Minimum documents per topic (10-100)

# Vectorizer
ngram_range = (1, 2)   # Unigrams and bigrams
min_df = 2             # Minimum document frequency
```

### Visualization Configuration

```python
# Minimum topic size to display
min_topic_size = 50    # Topics with fewer docs labeled as "Unlabelled"

# Plot dimensions
width = 1200
height = 750

# Interactive mode
interactive = False    # Set True for interactive HTML plot
```

## 🔍 Reproducibility

To ensure reproducibility:

1. **Fixed random seeds**: Set `RANDOM_SEED` in `config.py`
2. **Version pinning**: Use exact versions from `requirements.txt`
3. **Configuration logging**: All parameters are centralized in `config.py`
4. **Save models**: Use `pipeline.save_model()` to save trained models

```python
# Save model for later use
pipeline.save_model("./models/my_topic_model")

# Load model later
pipeline.load_model("./models/my_topic_model")
```

## 📝 Example Workflow

```python
import os
from dotenv import load_dotenv
from google import genai
from embeddings import GeminiEmbedder
from main_pipeline import TopicModelingPipeline
import pandas as pd

# Load data
df = pd.read_csv("your_data.csv")
documents = df['text_column'].tolist()

# Initialize
load_dotenv()
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
embedding_model = GeminiEmbedder(client=gemini_client)

# Create and run pipeline
pipeline = TopicModelingPipeline(embedding_model)
pipeline.build_model()
topics, probs = pipeline.fit(documents)

# Visualize
reduced_embeddings = pipeline.reduce_embeddings_for_viz(documents)
fig = pipeline.visualize(documents)

# Save outputs
os.makedirs("outputs", exist_ok=True)
fig.savefig("outputs/topic_map.png", dpi=300, bbox_inches='tight')
pipeline.save_model("outputs/topic_model")

# Get topic info
topic_info_df = pipeline.topic_model.get_topic_info()
topic_info_df.to_csv("outputs/topic_info.csv", index=False)

# Print top topics
print("\nTop 5 Topics:")
for i in range(min(5, len(topic_info_df))):
    topic_id = topic_info_df.iloc[i]['Topic']
    if topic_id != -1:  # Skip outlier topic
        info = pipeline.get_topic_summary(topic_id)
        print(f"\nTopic {topic_id}: {info['keywords_str']}")
        print(f"Document count: {info['count']}")
```

## 🛠️ Troubleshooting

### Common Issues

1. **Import Error: prompts.py not found**
   - You need to create `prompts.py` with your LLM prompts
   - The pipeline doesn't require it unless you use topic summary functions

2. **API Rate Limiting**
   - Adjust `rate_limit_delay` in `config.py` EMBEDDING_CONFIG
   - Reduce `batch_size` if needed

3. **Memory Issues**
   - Process documents in batches
   - Reduce `n_components` in UMAP config
   - Use a smaller embedding model

4. **Too many/few topics**
   - Increase `min_cluster_size` for fewer, larger topics
   - Decrease `min_cluster_size` for more, smaller topics
   - Adjust `n_neighbors` in UMAP config

## 📄 License

This code is provided as-is for research and educational purposes.

## 🤝 Contributing

To extend this pipeline:
1. Add new embedder classes to `embeddings.py`
2. Add new visualization functions to `visualization.py`
3. Update `config.py` with new parameters
4. Update this README with usage examples
