from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pickle

class MLModel:
    """
    Intent Classification Model using TF-IDF + Logistic Regression.
    
    Purpose: Classify user queries into educational categories to route to appropriate handlers.
    
    Categories:
    - admissions: Questions about enrollment, application process, requirements
    - exams: Questions about exams, test dates, preparation, results
    - scholarships: Questions about financial aid, scholarships, grants
    - policies: Questions about university/education policies, rules, procedures
    - general: General educational inquiries not fitting other categories
    
    Algorithm:
    1. TF-IDF Vectorization: Convert text to numerical features
       - TF (Term Frequency): How often term appears in document
       - IDF (Inverse Document Frequency): How unique term is across all documents
       - Result: Each query becomes a weighted vector (importance of each word)
    2. Logistic Regression: Binary classification algorithm generalized to multi-class
       - Fast training and inference
       - Interpretable predictions
       - Probability scores for confidence measurement
    
    Training Data: 15 labeled examples (3 per category)
    """
    
    def __init__(self):
        # TF-IDF Vectorizer: Converts text to numerical feature vectors
        # Parameters: Uses default settings for simplicity
        # - Converts all text to lowercase
        # - Removes common English stop words (the, a, is)
        # - Learns vocabulary during fit() on training data
        self.vectorizer = TfidfVectorizer()
        
        # Logistic Regression Classifier: Fast multi-class text classification
        # - Uses one-vs-rest strategy for 5 categories
        # - Learns linear decision boundaries in TF-IDF feature space
        self.model = LogisticRegression()
        
        # Train on initial dataset
        self._train()

    def _train(self):
        """
        Train the intent classification model on sample educational queries.
        
        Training Strategy:
        1. Define 15 labeled examples (3 per category)
        2. Vectorize to TF-IDF features (learn vocabulary and weights)
        3. Fit logistic regression classifier
        
        Note: This is a simple baseline. For production, collect real user queries
        and significantly expand training data (100+ examples per category recommended).
        """
        # Sample training data for educational queries
        texts = [
            "How to apply for university admission?",
            "What are the admission requirements?",
            "When is the exam schedule?",
            "How to prepare for exams?",
            "Information on scholarships available",
            "How to apply for financial aid?",
            "What are the latest education policies?",
            "Changes in academic policies",
            "General information about the university",
            "Contact details for student services",
            "How to register for courses?",
            "Exam results and grading",
            "Scholarship eligibility criteria",
            "Policy on student conduct",
            "Campus facilities and resources"
        ]
        # Corresponding labels: Which category does each query belong to?
        labels = [
            "admissions", "admissions", "exams", "exams",
            "scholarships", "scholarships", "policies", "policies",
            "general", "general", "admissions", "exams",
            "scholarships", "policies", "general"
        ]

        # Step 1: Vectorize training data
        # fit_transform learns vocabulary (word importance weights) from training texts
        # Returns: Sparse matrix where each row = query, each column = word/feature
        X = self.vectorizer.fit_transform(texts)
        
        # Step 2: Train classifier
        # Fits logistic regression to learn decision boundaries
        # Learns: Which words/features are important for each category
        self.model.fit(X, labels)

    def predict_intent(self, query):
        """
        Classify user query into one of 5 intent categories.
        
        Args:
            query (str): User question about education
            
        Returns:
            str: Category name ('admissions', 'exams', 'scholarships', 'policies', or 'general')
            
        Process:
        1. Vectorize query using same vocabulary learned during training
        2. Pass to logistic regression classifier
        3. Return predicted category
        """
        # Transform query using learned TF-IDF vectorizer
        # Uses vocabulary from training; treats unknown words as absent
        X = self.vectorizer.transform([query])
        
        # Predict category using trained logistic regression
        # Returns probability distribution across all 5 categories, picks argmax
        return self.model.predict(X)[0]