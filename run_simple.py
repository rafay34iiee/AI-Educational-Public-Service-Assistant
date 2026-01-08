#!/usr/bin/env python
"""
Simplified Terminal-based Model Interface
Demonstrates the ML model and basic system without requiring all LangChain dependencies
"""

from models.ml_model import MLModel
from utils.safety_checker import SafetyChecker
from utils.metrics_logger import MetricsLogger
import json
from datetime import datetime
import time

def print_separator():
    print("\n" + "="*80 + "\n")

def print_response(title, content):
    """Pretty print responses"""
    print(f"\n📋 {title}:")
    print("-" * 80)
    if isinstance(content, dict):
        print(json.dumps(content, indent=2))
    else:
        print(content)
    print("-" * 80)

def main():
    print_separator()
    print("🎓 EDUCATIONAL ASSISTANCE SYSTEM - TERMINAL MODE")
    print("Simplified Version - Core ML Model Demo")
    print_separator()
    
    # Initialize components
    print("🔧 Initializing components...")
    try:
        ml_model = MLModel()
        safety_checker = SafetyChecker()
        metrics_logger = MetricsLogger()
        print("✅ All components initialized successfully!\n")
    except Exception as e:
        print(f"❌ Error initializing: {e}")
        return
    
    # Main interaction loop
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
            start_time = time.time()
            
            print(f"\n🔄 Processing query #{query_count}...")
            
            # Step 1: Safety Check
            print("  1️⃣  Checking safety...")
            is_safe, safety_info = safety_checker.check(user_input)
            
            if not is_safe:
                print_response("⚠️  SAFETY ALERT", safety_info)
                print("❌ Query rejected for safety reasons.")
                continue
            
            print("  ✅ Safety check passed")
            
            # Step 2: Intent Classification
            print("  2️⃣  Classifying intent...")
            intent, confidence = ml_model.predict_intent(user_input)
            
            print_response("🎯 INTENT CLASSIFICATION RESULT", {
                "intent": intent,
                "confidence": f"{confidence:.2%}",
                "query": user_input
            })
            
            # Step 3: Generate synthetic response based on intent
            print("  3️⃣  Generating response...")
            
            response_map = {
                "admissions": "This question relates to university admission and enrollment. Common topics include application requirements, deadlines, and acceptance criteria. Please contact the admissions office for detailed information.",
                "exams": "This question relates to exams and testing. Key areas include test schedules, preparation resources, and result timelines. Visit the examination board website for the latest updates.",
                "scholarships": "This question relates to financial aid and scholarships. Information about eligibility, application process, and award amounts is available through the financial aid office.",
                "policies": "This question relates to educational policies. Academic policies, conduct rules, and institutional procedures are detailed in the student handbook.",
                "general": "This is a general educational inquiry. For more specific information, please contact the appropriate department or visit the main office."
            }
            
            answer = response_map.get(intent, "Unable to classify this query. Please rephrase your question.")
            
            processing_time = time.time() - start_time
            
            print_response("💬 RESPONSE", {
                "answer": answer,
                "intent": intent,
                "confidence": f"{confidence:.2%}",
                "processing_time": f"{processing_time:.3f}s"
            })
            
            # Step 4: Log metrics
            metrics_logger.log_query(user_input, intent, confidence, processing_time)
            
        except KeyboardInterrupt:
            print("\n\n⛔ Interrupted by user.")
            break
        except Exception as e:
            print(f"❌ Error processing query: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Session summary
    print_separator()
    print(f"📈 SESSION SUMMARY:")
    print(f"  - Total Queries Processed: {query_count}")
    print(f"  - Session End Time: {datetime.now().isoformat()}")
    print_separator()

if __name__ == "__main__":
    main()
