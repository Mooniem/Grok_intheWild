import os
import json
from typing import Dict, List


class ConversationParser:
    """Parses raw conversation data into cleaned format."""
    
    def __init__(
        self, 
        include_parent: bool = True, 
        include_root: bool = True
    ):
        self.include_parent = include_parent
        self.include_root = include_root
    
    def parse_single_conversation(self, item: Dict) -> str:
        """Parse a single conversation item into formatted text."""
        if not self.include_root and not self.include_parent:
            return (
                f"Grok Call: **{item.get('grok_call_username')}**: {item.get('grok_call_tweet', '')}\n"
                f"Grok Reply: **{item.get('grok_reply_username')}**: {item.get('grok_reply_tweet', '')}"
            )
        
        elif item.get('root_tweet_id', '') == item.get('grok_call_tweet_id', ''):
            return (
                f"User (Focal Tweet): **{item.get('focal_username')}**: {item.get('focal_tweet', '')}\n"
                f"Grok Call: **{item.get('grok_call_username')}**: {item.get('grok_call_tweet', '')}\n"
                f"Grok Reply: **{item.get('grok_reply_username')}**: {item.get('grok_reply_tweet', '')}"
            )
        
        elif item.get('grok_tweet_id', '') == item.get('focal_tweet_id', ''):
            return (
                f"Grok Call: **{item.get('grok_call_username')}**: {item.get('grok_call_tweet', '')}\n"
                f"Grok Reply: **{item.get('grok_reply_username')}**: {item.get('grok_reply_tweet', '')}"
            )
        
        else:
            return (
                f"Conversation Root Tweet: **{item.get('root_username')}**: {item.get('root_tweet', '')}\n"
                f"User (Focal Tweet): **{item.get('focal_username')}**: {item.get('focal_tweet', '')}\n"
                f"Grok Call: **{item.get('grok_call_username')}**: {item.get('grok_call_tweet', '')}\n"
                f"Grok Reply: **{item.get('grok_reply_username')}**: {item.get('grok_reply_tweet', '')}"
            )
    
    def parse_all(
        self, 
        input_json_file: str, 
        output_file: str,
        overwrite: bool = False
    ) -> Dict:
        """Parse all conversations from input file."""
        if os.path.exists(output_file) and not overwrite:
            print(f"File {output_file} exists. Use overwrite=True to replace.")
            return {}
        
        print(f"Loading data from {input_json_file}...")
        with open(input_json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        print(f"Parsing {len(data)} conversations...")
        parsed_conversations = {}
        
        for index, item in enumerate(data):
            triplet_id = item['triplet_id']
            raw_conversation = self.parse_single_conversation(item)
            
            parsed_conversations[triplet_id] = {
                "original_tweets": item,
                "cleaned_conversation": raw_conversation
            }
            
            if (index + 1) % 50 == 0:
                print(f"Parsed {index + 1}/{len(data)} conversations")
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(parsed_conversations, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(parsed_conversations)} conversations to {output_file}")
        return parsed_conversations