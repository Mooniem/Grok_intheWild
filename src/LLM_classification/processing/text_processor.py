"""Text processing utilities."""

import re


class TextProcessor:
    """Handles text processing operations like username anonymization."""
    
    @staticmethod
    def replace_usernames(text: str) -> str:
        """Replace usernames with anonymized versions."""
        username_map = {}
        user_counter = 1
        
        def replace_match(match):
            nonlocal user_counter
            
            username = match.group(1) if match.group(1) else match.group(2)
            
            # Don't replace "grok" (case insensitive)
            if username.lower() == 'grok':
                return match.group(0)
            
            if username not in username_map:
                username_map[username] = f"user{user_counter}"
                user_counter += 1
            
            if match.group(1):
                return f"@{username_map[username]}"
            else:
                return f"**{username_map[username]}**"
        
        username_regex = r'@([a-zA-Z0-9_.-]+)|\*\*([a-zA-Z0-9_.-]+)\*\*'
        return re.sub(username_regex, replace_match, text)