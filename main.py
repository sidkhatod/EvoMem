import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.orchestrator.graph import Orchestrator

def main():
    print("Initializing Long-Form Memory AI System...")
    app = Orchestrator()
    
    print("\nSystem Ready. Type 'exit' to quit.")
    history = []
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ["exit", "quit"]:
                break
                
            print("Processing...", end="", flush=True)
            result = app.run(user_input, history)
            response = result["response"]
            
            print(f"\rAI: {response}")
            
            # Update history locally (in production, managed by DB)
            history.append({"user": user_input, "assistant": response})
            if len(history) > 10:
                history.pop(0)
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    main()
