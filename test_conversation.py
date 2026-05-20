import os
import sys
import time

# Ensure app is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.orchestrator.graph import Orchestrator

def run_test():
    print("=== STARTING TEST CONVERSATION ===")
    
    # Check if services are reachable (Mock check)
    print("Checking services...")
    # In a real run, we'd ping localhost:6333, etc.
    
    try:
        app = Orchestrator()
    except Exception as e:
        print(f"Failed to initialize Orchestrator. Are services running via docker-compose? Error: {e}")
        return

    # Simulate conversation
    turns = [
        "Hi, I'm Srijan. I prefer coding in Python.",
        "What's my name?",
        "I also hate waiting for slow agents.",
        "What do I prefer and what do I hate?"
    ]

    history = []
    
    for i, turn in enumerate(turns):
        print(f"\n--- Turn {i+1} ---")
        print(f"User: {turn}")
        
        start_time = time.time()
        try:
            result = app.run(turn, history)
            response = result["response"]
            duration = time.time() - start_time
            
            print(f"AI: {response}")
            print(f"Latency: {duration:.3f}s")
            
            # Update history
            history.append({"user": turn, "assistant": response})
            
            # In a real test, we would assert that:
            # - Turn 1 triggers 'new memory' extraction
            # - Turn 2 retrieves 'Srijan' from vector/graph
            # - Turn 4 retrieves 'Python' and 'hates waiting'
            
        except Exception as e:
            print(f"Error processing turn: {e}")

    print("\n=== TEST COMPLETED ===")

if __name__ == "__main__":
    run_test()
