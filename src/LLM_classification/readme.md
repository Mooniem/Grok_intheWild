# LLM-classification 
classifying conversations using AI models (Gemini, OpenAI) with batch processing, automatic retries, and context caching.

## Features

- **Multi-Provider**: Google Gemini and OpenAI GPT support
- **Batch Processing**: Efficient handling of large datasets
- **Auto-Retry**: Intelligent retry logic for failed classifications
- **Context Caching**: Reduce API costs with Gemini caching (50-90% savings)
- **Crash-Resistant**: Atomic file operations with manifest tracking
- **Concurrent Processing**: Configurable concurrency controls

## Installation

```bash
pip install -r requirements.txt
```

Create `.env` file:
```env
GEMINI_API_KEY=your_key
OPENAI_KEY=your_key
```

## Quick Start

```python
import asyncio
from taxonomy_classifier.config.config_loader import ConfigLoader
from taxonomy_classifier.api.gemini_client import GeminiClient
from taxonomy_classifier.processing.batch_processor import BatchProcessor
from taxonomy_classifier.storage.batch_storage import BatchStorage

async def main():
    config = ConfigLoader.load("prompt_grok_roles.yaml")
    storage = BatchStorage("./output/batches")
    client = GeminiClient(api_key="your_key", config=config)
    processor = BatchProcessor(storage, client, batch_size=10, max_concurrent=4)
    
    with open("conversations.json") as f:
        conversations = json.load(f)
    
    results = await processor.process_all(conversations, retry_failed_first=True)

asyncio.run(main())
```

Or simply:
```bash
python main.py
```

## Project Structure

```
taxonomy_classifier/
├── config/
│   └── config_loader.py          # Configuration management
├── storage/
│   ├── batch_storage.py          # Batch operations
│   └── migration.py              # Storage migration
├── api/
│   ├── gemini_client.py          # Gemini implementation
│   └── openai_client.py          # OpenAI implementation
├── processing/
│   ├── text_processor.py         # Text utilities
│   ├── conversation_parser.py    # Parsing logic
│   └── batch_processor.py        # Batch orchestration
└── main.py
```

## Usage Examples

### Parse Conversations
```python
from taxonomy_classifier.processing.conversation_parser import ConversationParser

parser = ConversationParser(include_parent=True, include_root=True)
conversations = parser.parse_all("raw_data.json", "parsed.json")
```

### Use Gemini with Caching
```python
from taxonomy_classifier.api.gemini_client import GeminiClient

client = GeminiClient(api_key, config)
await client.create_cache()  # Auto-caches if system message > 32KB
result = await client.query_async(conversation, use_cache=True)
```

### Use OpenAI
```python
from taxonomy_classifier.api.openai_client import OpenAIClient

client = OpenAIClient(api_key, config)
result = await client.query_async(conversation)
```

### Batch Processing
```python
processor = BatchProcessor(
    storage=storage,
    model_client=client,
    batch_size=10,
    max_concurrent=4
)

results = await processor.process_all(conversations, retry_failed_first=True)
```

### Anonymize Text
```python
from taxonomy_classifier.processing.text_processor import TextProcessor

text = TextProcessor.replace_usernames("@john talks to @jane")
# Result: "@user1 talks to @user2"
```

## Configuration

Key parameters in `BatchProcessor`:
- `batch_size`: Conversations per batch (default: 10)
- `max_concurrent`: Simultaneous API requests (default: 4)
- `print_frequency`: Progress update interval (default: 20)

## API Reference

### Core Classes

**ConfigLoader**
```python
config = ConfigLoader.load("config.yaml")
ConfigLoader.clear_cache()
```

**BatchStorage**
```python
storage = BatchStorage("./batches")
storage.save_batch(results, batch_num=1)
all_results = storage.load_all_results()
```

**GeminiClient**
```python
client = GeminiClient(api_key, config)
await client.create_cache()
result = await client.query_async(text, use_cache=True, max_retries=3)
```

**OpenAIClient**
```python
client = OpenAIClient(api_key, config)
result = await client.query_async(text, max_retries=2)
```

**BatchProcessor**
```python
processor = BatchProcessor(storage, client, batch_size=10)
results = await processor.process_all(conversations, retry_failed_first=True)
```

**ConversationParser**
```python
parser = ConversationParser(include_parent=True, include_root=True)
conversations = parser.parse_all("input.json", "output.json")
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No API key detected | Check `.env` file has correct keys |
| Cache creation fails | System message must be >32KB (continues without cache) |
| Rate limit (429) | Reduce `max_concurrent` parameter |
| Corrupt batch file | Delete file and re-run (will reprocess) |
| Memory issues | Reduce `batch_size` |

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Extending the System

Add a new API provider:

```python
from taxonomy_classifier.api.base_client import BaseModelClient

class ClaudeClient(BaseModelClient):
    async def query_async(self, prompt: str, max_retries: int = 2):
        # Your implementation
        return result
```
