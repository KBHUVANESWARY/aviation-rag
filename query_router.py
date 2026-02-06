"""
Query Router with Confidence Thresholding
Routes questions to appropriate models based on complexity and confidence
"""

import re
from typing import Dict, Tuple, List
from enum import Enum

class QueryComplexity(Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"

class ModelType(Enum):
    FAST_SMALL = "llama3.2"  # Fast, cheap model for simple queries
    STRONG = "llama3.2"      # Same model but with different settings
    # In production, you might use: FAST_SMALL = "llama3.2:1b", STRONG = "llama3.2:3b"

class QueryRouter:
    """
    Routes queries based on complexity and manages confidence thresholding
    """
    
    def __init__(self):
        # Confidence thresholds
        self.HIGH_CONFIDENCE_THRESHOLD = 0.75  # Above this: answer directly
        self.LOW_CONFIDENCE_THRESHOLD = 0.40   # Below this: refuse to answer
        # Between thresholds: ask for clarification
        
        # Complexity indicators
        self.SIMPLE_INDICATORS = [
            r'\bwhat is\b',
            r'\bdefine\b',
            r'\bmeaning of\b',
            r'\bexplain\b',
            r'^(QNH|QFE|QFF|FL|MSL|AMSL)\b',  # Single acronyms
        ]
        
        self.COMPLEX_INDICATORS = [
            r'\bcompare\b',
            r'\bdifference between\b',
            r'\bcalculate\b',
            r'\bwhy\b.*\bhow\b',  # Multiple question words
            r'\bif.*then\b',  # Conditional logic
            r'\bmultiple\b',
            r'\bscenario\b',
            r'\bA\.\b.*B\.\b.*C\.\b.*D\.\b',  # Multiple choice with 4+ options
        ]
    
    def calculate_confidence(self, question: str, retrieved_docs: List, answer: str) -> Dict:
        """
        Calculate confidence score based on multiple factors
        
        Confidence Calculation:
        1. Retrieval Score (40%): How well documents match the query
        2. Answer Coherence (30%): How well-formed the answer is
        3. Source Consistency (30%): How consistent the sources are
        
        Returns:
            {
                "score": float (0-1),
                "level": str ("high", "medium", "low"),
                "factors": dict with breakdown
            }
        """
        factors = {}
        
        # Factor 1: Retrieval Score (40%)
        # Based on number and quality of retrieved documents
        if not retrieved_docs:
            retrieval_score = 0.0
        elif len(retrieved_docs) >= 3:
            retrieval_score = 0.9  # Good coverage
        elif len(retrieved_docs) == 2:
            retrieval_score = 0.7  # Moderate coverage
        else:
            retrieval_score = 0.5  # Limited coverage
        
        factors["retrieval_score"] = retrieval_score
        
        # Factor 2: Answer Coherence (30%)
        # Check if answer is well-formed and not an error message
        answer_lower = answer.lower()
        
        if "this information is not available" in answer_lower:
            coherence_score = 0.0
        elif any(err in answer_lower for err in ["error", "failed", "unavailable"]):
            coherence_score = 0.2
        elif len(answer.split()) < 10:
            coherence_score = 0.5  # Very short answer
        elif len(answer.split()) > 20:
            coherence_score = 0.9  # Detailed answer
        else:
            coherence_score = 0.7  # Moderate answer
        
        factors["coherence_score"] = coherence_score
        
        # Factor 3: Source Consistency (30%)
        # Check if multiple sources agree (based on content overlap)
        if len(retrieved_docs) <= 1:
            consistency_score = 0.6  # Single source
        else:
            # Check for keyword overlap between documents
            doc_texts = [doc.page_content.lower() for doc in retrieved_docs]
            
            # Extract key terms from question
            question_terms = set(re.findall(r'\b\w{4,}\b', question.lower()))
            
            # Count how many docs contain question terms
            matching_docs = sum(
                1 for doc in doc_texts 
                if any(term in doc for term in question_terms)
            )
            
            consistency_score = min(matching_docs / len(retrieved_docs), 1.0)
        
        factors["consistency_score"] = consistency_score
        
        # Calculate weighted final score
        final_score = (
            retrieval_score * 0.4 +
            coherence_score * 0.3 +
            consistency_score * 0.3
        )
        
        # Determine confidence level
        if final_score >= self.HIGH_CONFIDENCE_THRESHOLD:
            level = "high"
        elif final_score >= self.LOW_CONFIDENCE_THRESHOLD:
            level = "medium"
        else:
            level = "low"
        
        return {
            "score": round(final_score, 3),
            "level": level,
            "factors": {
                "retrieval": round(retrieval_score, 3),
                "coherence": round(coherence_score, 3),
                "consistency": round(consistency_score, 3)
            }
        }
    
    def classify_query_complexity(self, question: str) -> Tuple[QueryComplexity, Dict]:
        """
        Classify query complexity based on linguistic patterns
        
        Returns:
            (complexity_level, reasoning_dict)
        """
        question_lower = question.lower()
        reasoning = {
            "simple_matches": [],
            "complex_matches": [],
            "word_count": len(question.split()),
            "question_marks": question.count("?")
        }
        
        # Check for simple indicators
        for pattern in self.SIMPLE_INDICATORS:
            if re.search(pattern, question_lower):
                reasoning["simple_matches"].append(pattern)
        
        # Check for complex indicators
        for pattern in self.COMPLEX_INDICATORS:
            if re.search(pattern, question_lower):
                reasoning["complex_matches"].append(pattern)
        
        # Decision logic
        if reasoning["complex_matches"]:
            complexity = QueryComplexity.COMPLEX
        elif reasoning["simple_matches"] and reasoning["word_count"] < 15:
            complexity = QueryComplexity.SIMPLE
        elif reasoning["word_count"] > 25 or reasoning["question_marks"] > 1:
            complexity = QueryComplexity.COMPLEX
        else:
            complexity = QueryComplexity.MODERATE
        
        return complexity, reasoning

    def route_query(self, question: str, complexity: QueryComplexity) -> Dict:
        """
        Route query to appropriate model based on complexity

        Routing Logic:
        - SIMPLE: Fast model with minimal settings (cheap, fast)
        - MODERATE: Fast model with standard settings
        - COMPLEX: Strong model with enhanced settings (slower, better)

        Returns:
            {
                "model": ModelType,
                "settings": dict,
                "reasoning": str
            }
        """
        if complexity == QueryComplexity.SIMPLE:
            return {
                "model": ModelType.FAST_SMALL,
                "settings": {
                    "temperature": 0,
                    "num_predict": 100,  # Short answers
                    "top_k": 10,
                    "num_ctx": 1024  # Small context
                },
                "reasoning": "Simple factual query - using fast model with minimal settings"
            }

        elif complexity == QueryComplexity.MODERATE:
            return {
                "model": ModelType.FAST_SMALL,
                "settings": {
                    "temperature": 0.1,
                    "num_predict": 150,
                    "top_k": 20,
                    "num_ctx": 2048
                },
                "reasoning": "Moderate query - using fast model with standard settings"
            }

        else:  # COMPLEX
            return {
                "model": ModelType.STRONG,
                "settings": {
                    "temperature": 0.2,  # Slightly higher for reasoning
                    "num_predict": 250,  # Longer answers
                    "top_k": 40,
                    "num_ctx": 4096  # Larger context
                },
                "reasoning": "Complex query requiring reasoning - using strong model with enhanced settings"
            }

    def should_refuse_or_clarify(self, confidence: Dict, question: str) -> Dict:
        """
        Decide whether to refuse, ask for clarification, or proceed

        Decision Logic:
        - confidence < 0.40: REFUSE (too uncertain)
        - 0.40 <= confidence < 0.75: CLARIFY (ask follow-up)
        - confidence >= 0.75: PROCEED (answer directly)

        Returns:
            {
                "action": str ("proceed", "clarify", "refuse"),
                "message": str (clarification question or refusal message),
                "reasoning": str
            }
        """
        score = confidence["score"]
        level = confidence["level"]

        if level == "low":
            # REFUSE: Confidence too low
            return {
                "action": "refuse",
                "message": (
                    "I don't have enough confidence to answer this question accurately. "
                    "The retrieved information may not be sufficient or relevant. "
                    f"(Confidence: {score:.1%})\n\n"
                    "Please try:\n"
                    "• Rephrasing your question more specifically\n"
                    "• Breaking it into smaller questions\n"
                    "• Asking about a specific aviation regulation or manual section"
                ),
                "reasoning": f"Confidence score {score:.3f} below threshold {self.LOW_CONFIDENCE_THRESHOLD}"
            }

        elif level == "medium":
            # CLARIFY: Ask follow-up question
            clarification = self._generate_clarification(question, confidence)
            return {
                "action": "clarify",
                "message": clarification,
                "reasoning": f"Confidence score {score:.3f} in medium range - requesting clarification"
            }

        else:  # high
            # PROCEED: Answer directly
            return {
                "action": "proceed",
                "message": None,
                "reasoning": f"Confidence score {score:.3f} above threshold {self.HIGH_CONFIDENCE_THRESHOLD}"
            }

    def _generate_clarification(self, question: str, confidence: Dict) -> str:
        """Generate appropriate clarification question based on confidence factors"""
        factors = confidence["factors"]

        # Identify weakest factor
        if factors["retrieval"] < 0.5:
            return (
                f"I found limited information about your question. "
                f"(Confidence: {confidence['score']:.1%})\n\n"
                "Could you clarify:\n"
                "• Which specific aviation manual or regulation are you referring to?\n"
                "• Are you asking about a specific aircraft type or operation?"
            )

        elif factors["coherence"] < 0.5:
            return (
                f"I'm having difficulty forming a clear answer. "
                f"(Confidence: {confidence['score']:.1%})\n\n"
                "Could you help by:\n"
                "• Rephrasing your question more specifically?\n"
                "• Providing more context about what you're trying to understand?"
            )

        else:  # consistency issue
            return (
                f"I found multiple sources with potentially conflicting information. "
                f"(Confidence: {confidence['score']:.1%})\n\n"
                "Could you specify:\n"
                "• Which regulation or standard you're referring to (ICAO, FAA, EASA)?\n"
                "• The specific context or scenario you're asking about?"
            )

