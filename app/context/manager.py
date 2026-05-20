from typing import List, Dict, Any
import tiktoken

class ContextManager:
    def __init__(self, model_name: str = "gpt-4", max_tokens: int = 8000):
        # Using tiktoken as a proxy for token counting, though Qwen has its own tokenizer
        self.tokenizer = tiktoken.get_encoding("cl100k_base") 
        self.max_tokens = max_tokens
        self.system_prompt_tokens = 500 # Reserve for system prompt

    def count_tokens(self, text: str) -> int:
        return len(self.tokenizer.encode(text))

    def construct_context(self, 
                          query: str, 
                          stm_history: List[Dict[str, str]], 
                          retrieved_memories: List[Dict[str, Any]],
                          system_rules: str) -> str:
        
        budget = self.max_tokens - self.count_tokens(query) - self.system_prompt_tokens
        
        context_parts = []
        
        # 1. Add System Rules (Priority)
        context_parts.append(f"SYSTEM RULES:\n{system_rules}")
        budget -= self.count_tokens(system_rules)
        
        # 2. Add Short Term Memory (STM) - simple sliding window
        stm_text = ""
        for turn in reversed(stm_history):
            turn_text = f"User: {turn['user']}\nAssistant: {turn['assistant']}\n"
            turn_cost = self.count_tokens(turn_text)
            if budget - turn_cost > 0:
                stm_text = turn_text + stm_text
                budget -= turn_cost
            else:
                break
        
        if stm_text:
            context_parts.append(f"RECENT CONVERSATION:\n{stm_text}")
            
        # 3. Add Long Term Memories (Retrieved)
        ltm_text = ""
        for mem in retrieved_memories:
            content = mem.get('payload', {}).get('text', str(mem))
            mem_text = f"- {content}\n"
            mem_cost = self.count_tokens(mem_text)
            if budget - mem_cost > 0:
                ltm_text += mem_text
                budget -= mem_cost
            else:
                break
                
        if ltm_text:
            context_parts.append(f"RELEVANT MEMORIES:\n{ltm_text}")
            
        return "\n\n".join(context_parts)
