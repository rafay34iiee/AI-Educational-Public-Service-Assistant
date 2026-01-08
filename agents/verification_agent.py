from typing import List, Dict
import re

class VerificationAgent:
    """
    Answer Verification Agent using source document support analysis.
    
    Purpose: Assess whether generated answers are grounded in source documents.
    
    Key Metrics:
    1. Keyword Overlap: % of answer keywords found in sources
    2. Presence Score: % of answer content present in sources
    3. Confidence Score: Weighted combination (60% overlap + 40% presence)
    
    Why Verification Matters:
    - Prevents hallucination: LLMs can generate plausible but false information
    - Identifies when sources lack sufficient information
    - Provides confidence scores to users
    - Flags uncertain answers for manual review
    
    Design Trade-offs:
    - Simple rules-based approach (fast, interpretable, no ML training)
    - vs. More complex: Could use ML classifier trained on human judgments
    - Current approach is transparent: Users understand WHY confidence is low
    """
    
    def __init__(self, confidence_threshold=0.5):
        """
        Initialize the verification agent.
        
        Args:
            confidence_threshold: Minimum confidence score (0-1) to consider answer supported.
                                 Default 0.5 (50% - more than half of answer must be supported)
        """
        self.confidence_threshold = confidence_threshold

    def _extract_keywords(self, text: str) -> set:
        """
        Extract meaningful keywords from text for comparison.
        
        Process:
        1. Lowercase normalization (case-insensitive matching)
        2. Tokenization by word boundaries (\b\w+\b regex)
        3. Remove common stop words (the, a, is, etc.) that add no meaning
        4. Filter short words (<3 chars) that are usually ambiguous
        
        Args:
            text (str): Input text to extract keywords from
            
        Returns:
            set: Set of meaningful keywords (lowercased, no stopwords)
            
        Example:
            "The student must have a 3.5 GPA" → {'student', 'gpa', '3.5'}
        """
        # Extract all word-like tokens
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Common English stop words that carry no meaning for verification
        stop_words = {'the', 'a', 'an', 'and', 'or', 'is', 'are', 'was', 'were', 'to', 'for', 'of', 'in', 'on', 'at', 'by', 'with', 'this', 'that', 'these', 'those'}
        
        # Keep: words not in stop list AND longer than 2 chars
        return set(word for word in words if word not in stop_words and len(word) > 2)

    def _calculate_keyword_overlap(self, answer: str, source_documents: List[str]) -> float:
        """
        Calculate keyword overlap between answer and source documents.
        
        Metric: % of answer keywords found somewhere in sources
        
        Formula: |answer_keywords ∩ source_keywords| / |answer_keywords|
        
        Range: 0.0 (no shared keywords) to 1.0 (all keywords in sources)
        
        Interpretation:
        - 0.8+: Strong overlap - answer heavily uses source vocabulary
        - 0.5-0.8: Moderate overlap - some source content used
        - 0.2-0.5: Weak overlap - mostly new vocabulary not in sources
        - <0.2: Very weak - answer introduces many unsourced concepts
        
        Args:
            answer (str): Generated answer to verify
            source_documents (List[str]): List of source document chunks
            
        Returns:
            float: Overlap ratio (0-1)
        """
        # No sources = no possible support
        if not source_documents:
            return 0.0
        
        # Extract keywords from answer
        answer_keywords = self._extract_keywords(answer)
        
        # If answer has no keywords (very short/empty), overlap is 0
        if not answer_keywords:
            return 0.0
        
        # Combine all source documents into single searchable text
        combined_sources = " ".join(source_documents)
        source_keywords = self._extract_keywords(combined_sources)
        
        # Find intersection (keywords present in both)
        overlap = answer_keywords.intersection(source_keywords)
        
        # Calculate ratio: shared_keywords / answer_keywords
        overlap_ratio = len(overlap) / len(answer_keywords) if answer_keywords else 0.0
        
        return overlap_ratio

    def _calculate_presence_score(self, answer: str, source_documents: List[str]) -> float:
        """
        Calculate how much of answer content is actually present in sources.
        
        More strict than keyword overlap:
        - Keyword overlap: Individual words present
        - Presence score: Multi-word phrases/sentences actually appear
        
        Method: Sentence-level matching
        1. Split answer into sentences/phrases
        2. For each sentence, check if 60%+ of its words appear in sources
        3. Return % of answer sentences found
        
        Range: 0.0 (no sentences matched) to 1.0 (all sentences in sources)
        
        Interpretation:
        - 0.7+: Most answer content is in sources (high confidence)
        - 0.4-0.7: Some answer content in sources (moderate confidence)
        - 0.2-0.4: Few sentences matched (low confidence)
        - <0.2: Almost no sentences matched (very low confidence)
        
        Args:
            answer (str): Generated answer to verify
            source_documents (List[str]): List of source document chunks
            
        Returns:
            float: Presence ratio (0-1)
        """
        # No sources = no possible presence
        if not source_documents:
            return 0.0
        
        # Split answer into sentences/phrases
        # Regex: Split on sentence endings (., !, ?)
        sentences = re.split(r'[.!?]+', answer.lower())
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # If answer has no sentences, presence is 0
        if not sentences:
            return 0.0
        
        # Combine all sources into searchable text
        combined_sources = " ".join(source_documents).lower()
        
        # Check how many answer sentences appear in sources
        found_count = 0
        for sentence in sentences:
            # Extract meaningful words from sentence
            words = re.findall(r'\b\w+\b', sentence)
            words = [w for w in words if len(w) > 2]  # Remove short words
            
            if words:
                # Count how many words of this sentence are in sources
                match_count = sum(1 for word in words if word in combined_sources)
                
                # Sentence is "matched" if 60%+ of its words appear in sources
                # 60% threshold chosen to allow minor rewording while ensuring content presence
                if match_count / len(words) > 0.6:
                    found_count += 1
        
        # Calculate presence: found_sentences / total_sentences
        presence_score = found_count / len(sentences) if sentences else 0.0
        return presence_score

    def verify_answer(self, answer: str, source_documents: List[str], query: str = "") -> Dict:
        """
        Verify if the answer is supported by source documents.
        
        Complete verification report with multiple metrics and flags.
        
        Workflow:
        1. Calculate keyword overlap (0-1)
        2. Calculate presence score (0-1)
        3. Combine into confidence score: 60% keyword_overlap + 40% presence
        4. Compare to threshold (default 0.5)
        5. Generate uncertainty flags for human review
        
        Args:
            answer (str): The generated answer to verify
            source_documents (List[str]): List of source document texts
            query (str): Optional original user query for context
        
        Returns:
            dict: Comprehensive verification report with:
            {
                "is_supported": bool - Confidence >= threshold?
                "confidence_score": float (0-1) - Overall confidence
                "keyword_overlap": float (0-1) - Keyword match ratio
                "presence_score": float (0-1) - Sentence match ratio
                "uncertain_flags": list - Human-readable warning messages
                "explanation": str - Summary of verification result
                "recommendation": str - Suggested action (review sources / answer reliable)
            }
        """
        
        # STEP 1: Calculate keyword overlap
        # How many unique words from answer appear in sources?
        keyword_overlap = self._calculate_keyword_overlap(answer, source_documents)
        
        # STEP 2: Calculate presence score
        # How many answer sentences actually appear in sources?
        presence_score = self._calculate_presence_score(answer, source_documents)
        
        # STEP 3: Weighted confidence score
        # 60% weight on keyword_overlap (broad vocabulary match)
        # 40% weight on presence_score (specific content match)
        # Rationale: Vocabulary match is more frequent, but sentence match is stricter
        confidence_score = (keyword_overlap * 0.6 + presence_score * 0.4)
        
        # STEP 4: Support determination
        is_supported = confidence_score >= self.confidence_threshold
        
        # STEP 5: Generate uncertainty flags
        # Multiple specific flags help users understand confidence issues
        uncertain_flags = []
        
        if not source_documents:
            uncertain_flags.append("⚠️ No source documents available for verification")
        
        if confidence_score < 0.3:
            uncertain_flags.append("⚠️ Answer has minimal support from source documents")
        elif confidence_score < self.confidence_threshold:
            uncertain_flags.append(f"⚠️ Answer confidence ({confidence_score:.0%}) below threshold ({self.confidence_threshold:.0%})")
        
        if keyword_overlap < 0.4:
            uncertain_flags.append("⚠️ Limited keyword overlap with source documents")
        
        if presence_score < 0.5:
            uncertain_flags.append("⚠️ Less than 50% of answer content found in sources")
        
        if len(answer.split()) < 10:
            uncertain_flags.append("⚠️ Answer is very short - may lack sufficient detail")
        
        # STEP 6: Generate human-readable explanation
        if is_supported:
            explanation = f"✅ Answer is supported by source documents (confidence: {confidence_score:.0%})"
        else:
            explanation = f"❌ Answer may not be fully supported (confidence: {confidence_score:.0%}). Please verify with source documents."
        
        return {
            "is_supported": is_supported,
            "confidence_score": confidence_score,
            "keyword_overlap": keyword_overlap,
            "presence_score": presence_score,
            "uncertain_flags": uncertain_flags,
            "explanation": explanation,
            "recommendation": "Consult source documents" if not is_supported else "Answer appears reliable"
        }
