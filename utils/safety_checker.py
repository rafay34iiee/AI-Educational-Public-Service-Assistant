import re
from typing import Dict, List, Tuple
from enum import Enum

class SafetyLevel(Enum):
    """Safety risk levels"""
    SAFE = "safe"
    WARNING = "warning"
    BLOCKED = "blocked"

class SafetyChecker:
    """
    Implements safety checks and disclaimers to prevent:
    - Legal advice
    - Personal data collection
    - Medical/health misinformation
    - Financial advice
    - Sensitive information exposure
    """
    
    def __init__(self):
        """Initialize safety patterns and rules."""
        
        # Legal-related keywords
        self.legal_keywords = {
            r'\blegal\b', r'\blaw\b', r'\battorney\b', r'\blawyer\b',
            r'\bcourt\b', r'\bsue\b', r'\blitigation\b', r'\bcontract\b',
            r'\brights\b', r'\bliability\b', r'\blegally\b', r'\bjudge\b',
            r'\bevidence\b', r'\bcompliance\b', r'\bregulation\b'
        }
        
        # Personal data keywords to avoid collection
        self.personal_data_keywords = {
            r'\bphone\b', r'\bemail\b', r'\baddress\b', r'\bssn\b',
            r'\bpassword\b', r'\bcredit\s+card\b', r'\bbank\s+account\b',
            r'\bname\b', r'\bdate\s+of\s+birth\b', r'\bidentification\b',
            r'\bpersonal\s+information\b', r'\bprivate\b'
        }
        
        # Medical/health keywords
        self.medical_keywords = {
            r'\bmedical\b', r'\bhealth\b', r'\bdisease\b', r'\btreatment\b',
            r'\bmedicine\b', r'\bdiagnosis\b', r'\bsymptom\b', r'\bcure\b',
            r'\btherapy\b', r'\bdrug\b', r'\bprescription\b', r'\bdoctor\b'
        }
        
        # Financial/investment keywords
        self.financial_keywords = {
            r'\binvest\b', r'\bstock\b', r'\bbond\b', r'\bcryptocurrency\b',
            r'\btrading\b', r'\bfinancial\s+advice\b', r'\bmoney\b',
            r'\bloan\b', r'\bmortgage\b', r'\bwealth\b'
        }
        
        # Political/controversial keywords
        self.political_keywords = {
            r'\bvote\b', r'\bpolitics\b', r'\bcandidate\b', r'\bparty\b',
            r'\belection\b', r'\bgovernment\b', r'\bpolicy\b', r'\bpartisan\b'
        }

    def check_query_safety(self, query: str) -> Dict:
        """
        Check if a query contains potentially unsafe content.
        
        Args:
            query: User query to check
        
        Returns:
            Dictionary with safety assessment
        """
        query_lower = query.lower()
        
        # Check for different risk types
        legal_risk = self._check_pattern_match(query_lower, self.legal_keywords)
        personal_data_risk = self._check_pattern_match(query_lower, self.personal_data_keywords)
        medical_risk = self._check_pattern_match(query_lower, self.medical_keywords)
        financial_risk = self._check_pattern_match(query_lower, self.financial_keywords)
        political_risk = self._check_pattern_match(query_lower, self.political_keywords)
        
        # Determine overall safety level
        safety_level = SafetyLevel.SAFE
        triggered_categories = []
        disclaimers = []
        
        if legal_risk:
            safety_level = SafetyLevel.WARNING
            triggered_categories.append("legal")
            disclaimers.append(self._get_legal_disclaimer())
        
        if personal_data_risk:
            safety_level = SafetyLevel.BLOCKED
            triggered_categories.append("personal_data")
            disclaimers.append(self._get_personal_data_disclaimer())
        
        if medical_risk:
            safety_level = SafetyLevel.WARNING
            triggered_categories.append("medical")
            disclaimers.append(self._get_medical_disclaimer())
        
        if financial_risk:
            safety_level = SafetyLevel.WARNING
            triggered_categories.append("financial")
            disclaimers.append(self._get_financial_disclaimer())
        
        if political_risk:
            safety_level = SafetyLevel.WARNING
            triggered_categories.append("political")
            disclaimers.append(self._get_political_disclaimer())
        
        return {
            "safety_level": safety_level.value,
            "is_safe": safety_level != SafetyLevel.BLOCKED,
            "triggered_categories": triggered_categories,
            "disclaimers": disclaimers,
            "block_message": self._get_block_message() if safety_level == SafetyLevel.BLOCKED else None
        }

    def filter_response(self, response: str) -> Tuple[str, List[str]]:
        """
        Filter response for potentially sensitive content.
        
        Args:
            response: Generated response text
        
        Returns:
            Tuple of (filtered_response, warnings)
        """
        warnings = []
        filtered_response = response
        
        # Check for personal data patterns in response
        if self._contains_pii(response):
            warnings.append("⚠️ Response may contain personally identifiable information.")
            filtered_response = self._redact_pii(response)
        
        # Check for overly medical/health claims
        if self._contains_medical_claims(response):
            warnings.append("⚠️ This response contains health-related information. Consult a healthcare professional.")
        
        # Check for absolute guarantees (misinformation indicator)
        if self._contains_absolute_claims(response):
            warnings.append("⚠️ Response contains definitive claims. Verify with authoritative sources.")
        
        return filtered_response, warnings

    def _check_pattern_match(self, text: str, patterns: set) -> bool:
        """Check if text matches any pattern in the set."""
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _contains_pii(self, text: str) -> bool:
        """Detect personally identifiable information patterns."""
        pii_patterns = [
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'\b\d{16}\b',  # Credit card
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
            r'\b\d{3}[-]?\d{3}[-]?\d{4}\b',  # Phone
        ]
        
        for pattern in pii_patterns:
            if re.search(pattern, text):
                return True
        return False

    def _redact_pii(self, text: str) -> str:
        """Redact personally identifiable information from text."""
        # Redact SSN
        text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED-SSN]', text)
        
        # Redact credit card
        text = re.sub(r'\b\d{16}\b', '[REDACTED-CC]', text)
        
        # Redact email
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[REDACTED-EMAIL]', text)
        
        # Redact phone
        text = re.sub(r'\b\d{3}[-]?\d{3}[-]?\d{4}\b', '[REDACTED-PHONE]', text)
        
        return text

    def _contains_medical_claims(self, text: str) -> bool:
        """Detect medical/health claims."""
        medical_claim_patterns = [
            r'(will|can|cure|treat|heal|prevent)\s+(disease|condition|illness)',
            r'(proven|guaranteed)\s+(cure|treatment)',
            r'stop\s+(taking|using).*medication'
        ]
        
        for pattern in medical_claim_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _contains_absolute_claims(self, text: str) -> bool:
        """Detect absolute claims that could indicate misinformation."""
        absolute_patterns = [
            r'\balways\b.*\b(will|works|happens)\b',
            r'\bnever\b.*\b(fails|wrong)\b',
            r'\b100%\b.*\b(guaranteed|proven|effective)\b',
            r'\bproven\s+fact\b',
        ]
        
        for pattern in absolute_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _get_legal_disclaimer(self) -> str:
        return """
⚖️ **Legal Disclaimer:**
This system is NOT a substitute for legal advice. For legal matters, please consult with a qualified attorney. 
The responses provided are for informational purposes only and do not constitute legal counsel.
"""

    def _get_personal_data_disclaimer(self) -> str:
        return """
🔒 **Privacy & Security Warning:**
DO NOT share personal information (passwords, SSN, credit card numbers, addresses, etc.) through this system.
This is not a secure channel for sensitive personal information. Your privacy is important - protect your data.
"""

    def _get_medical_disclaimer(self) -> str:
        return """
⚕️ **Medical Disclaimer:**
This system is NOT a substitute for professional medical advice. For health concerns, consult a licensed healthcare provider.
Never ignore professional medical advice or delay seeking treatment based on this information.
"""

    def _get_financial_disclaimer(self) -> str:
        return """
💰 **Financial Disclaimer:**
This system does NOT provide financial advice. For investment decisions, consult a qualified financial advisor.
Past performance does not guarantee future results. All investments carry risk, including potential loss of principal.
"""

    def _get_political_disclaimer(self) -> str:
        return """
🗳️ **Political Neutrality Notice:**
This system aims to provide balanced, factual information. Political topics involve diverse viewpoints.
Always verify information from multiple reliable sources and form your own informed opinions.
"""

    def _get_block_message(self) -> str:
        return """
❌ **Query Cannot Be Processed**

This query appears to request assistance with activities that could involve personal data collection or security risks.
For your safety and privacy, this request cannot be processed through this system.

If you have legitimate educational questions, please rephrase without sharing sensitive personal information.
"""

    def get_general_disclaimer(self) -> str:
        """Get general system disclaimer."""
        return """
📋 **System Disclaimer:**
This AI-driven Educational Assistance System is designed to provide information about educational policies and procedures.

**Important Notes:**
1. ⚖️ This system does NOT provide legal, medical, or financial advice
2. 🔒 Do not share personal or sensitive information
3. ✅ Always verify critical information with official sources
4. 📚 Information is based on training data and may not be current
5. 🤖 Responses are AI-generated and may contain errors

For official guidance, contact your institution's student services, legal department, or appropriate authorities.
"""
