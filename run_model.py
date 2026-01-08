#!/usr/bin/env python
"""
Terminal-based interface for the Educational Assistance System
"""

from agents.agent import AssistanceAgent
import json
from datetime import datetime

def print_separator():
    print("\n" + "="*80 + "\n")

def print_response(response):
    """Pretty print the agent response"""
    print("\n📋 RESPONSE:")
    print("-" * 80)
    if isinstance(response, dict):
        print(json.dumps(response, indent=2))
    else:
        print(response)
    print("-" * 80)

def main():
    print_separator()
    print("🎓 EDUCATIONAL ASSISTANCE SYSTEM - TERMINAL MODE")
    print("Powered by LangChain, FAISS, and Advanced NLP")
    print_separator()
    
    # Initialize the agent
    print("🔧 Initializing agent...")
    try:
        agent = AssistanceAgent()
        print("✅ Agent initialized successfully!\n")
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        return
    
    # Main loop
    print("📝 Enter your educational questions (type 'quit' or 'exit' to stop):\n")
    
    query_count = 0
    while True:
        try:
            user_input = input("\n❓ Your question: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Thank you for using the Educational Assistance System!")
                break
            
            if not user_input:
                print("⚠️  Please enter a valid question.")
                continue
            
            query_count += 1
            print(f"\n🔄 Processing query #{query_count}...")
            
            # Get response from agent
            response = agent.process_query(user_input)
            print_response(response)
            
            # Show metadata if available
            if isinstance(response, dict):
                if "metadata" in response:
                    print("\n📊 METADATA:")
                    metadata = response["metadata"]
                    print(f"  - Intent: {metadata.get('intent', 'N/A')}")
                    print(f"  - Confidence: {metadata.get('confidence', 'N/A')}")
                    print(f"  - Processing Time: {metadata.get('processing_time', 'N/A')}s")
                    print(f"  - Retrieval Count: {metadata.get('retrieval_count', 'N/A')}")
                    
        except KeyboardInterrupt:
            print("\n\n⛔ Interrupted by user.")
            break
        except Exception as e:
            print(f"❌ Error processing query: {e}")
            continue
    
    print_separator()
    print(f"📈 Session Summary:")
    print(f"  - Total Queries: {query_count}")
    print(f"  - Timestamp: {datetime.now().isoformat()}")
    print_separator()

if __name__ == "__main__":
    main()
