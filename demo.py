#!/usr/bin/env python
"""
Simple Terminal-based ML Model Demo
Direct implementation without external dependencies
"""

from models.ml_model import MLModel
import time

def main():
    print("\n" + "="*80)
    print("🎓 EDUCATIONAL ASSISTANCE SYSTEM - TERMINAL MODE")
    print("="*80 + "\n")
    
    # Initialize model
    print("🔧 Loading ML Model...")
    try:
        model = MLModel()
        print("✅ Model loaded successfully!\n")
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    print("📝 Ask educational questions about:")
    print("   • Admissions and enrollment")
    print("   • Exams and testing")
    print("   • Scholarships and financial aid")
    print("   • Policies and procedures")
    print("   • General educational topics")
    print("\nType 'quit' or 'exit' to stop.\n")
    
    query_count = 0
    
    while True:
        try:
            user_input = input("❓ Your question: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            if not user_input:
                continue
            
            query_count += 1
            start = time.time()
            
            # Predict intent
            intent = model.predict_intent(user_input)
            elapsed = time.time() - start
            
            # Map intent to description and generate answers
            answers = {
                "admissions": {
                    "category": "Question about enrollment, application, requirements",
                    "answer": "To apply for admission, you need to:\n      • Submit completed application form\n      • Provide academic transcripts\n      • Write statement of purpose\n      • Meet minimum GPA requirements (typically 3.0+)\n      • Submit standardized test scores\n      • Application deadline: Usually 30 days before semester starts\n      Contact the Admissions Office for more details."
                },
                "exams": {
                    "category": "Question about exams, test dates, preparation, results",
                    "answer": "Exam Information:\n      • Midterm exams: Usually in Week 7-8\n      • Final exams: During the designated exam period\n      • Preparation: Review course materials, attend tutoring sessions\n      • Results: Posted 2 weeks after exams\n      • Retake policy: Available for scores below 60%\n      Check your student portal for specific exam schedules."
                },
                "scholarships": {
                    "category": "Question about financial aid, scholarships, grants",
                    "answer": "Available Scholarships:\n      • Merit scholarships: Based on academic achievement (up to $5,000/year)\n      • Need-based aid: For qualifying students\n      • Department scholarships: Specific to your field of study\n      • Eligibility: Maintain 3.0+ GPA, full-time enrollment\n      • Application: Through financial aid office\n      • Deadline: Usually March 31st\n      Visit the Financial Aid Office or their website for applications."
                },
                "policies": {
                    "category": "Question about university/education policies and procedures",
                    "answer": "Key Academic Policies:\n      • Attendance: 80% minimum for credit\n      • Academic honesty: Zero tolerance for plagiarism\n      • Grade appeals: Must file within 10 days of posting\n      • Course withdrawal: Before end of Week 8\n      • Leave of absence: Up to 1 year, application required\n      • Grade point requirements: 2.0 minimum to progress\n      Full policies available in the Student Handbook."
                },
                "general": {
                    "category": "General educational inquiry",
                    "answer": "General Information:\n      • Office hours: Check department websites\n      • Library services: Available 8am-10pm weekdays\n      • Tutoring center: Free peer tutoring available\n      • Student support: Counseling, disability services, career center\n      • Registrar: For transcripts and enrollment verification\n      • IT support: Help with student portal and email\n      Contact the main information desk for additional assistance."
                }
            }
            
            response = answers.get(intent, {"category": "Unknown", "answer": "Unable to provide answer."})
            
            print(f"\n{'='*70}")
            print(f"📌 Intent: {intent.upper()}")
            print(f"📋 Category: {response['category']}")
            print(f"{'='*70}")
            print(f"\n💬 Answer:\n{response['answer']}")
            print(f"\n⏱️  Processing time: {elapsed:.3f}s")
            print()
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}\n")
    
    print("\n" + "="*80)
    print(f"Processed {query_count} queries. Goodbye!")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
