import numpy as np
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class AdaptiveDifficultyEngine:
    """
    Adjusts difficulty levels based on user performance
    ISSUE: Thread safety not considered for concurrent updates
    """
    
    def __init__(self):
        self.difficulty_levels = {
            "easy": 1,
            "medium": 2,
            "hard": 3,
            "expert": 4
        }
        self.proficiency_thresholds = [0, 40, 60, 80, 100]
    
    def calculate_next_difficulty(self, current_score, current_difficulty, attempts_count):
        """
        Calculate next difficulty based on performance
        ISSUE: No consideration for learning curve (early attempts should be more forgiving)
        ISSUE: attempts_count parameter not used effectively
        """
        if current_score >= 85:
            return "hard" if current_difficulty != "expert" else "expert"
        elif current_score >= 70:
            return "medium"
        elif current_score >= 50:
            return "easy"
        else:
            # ISSUE: Stays on same difficulty even with poor performance
            # This contradicts mobile-app expectations for difficulty reset
            return current_difficulty
    
    def get_recommended_topics(self, user_proficiency, completed_topics):
        """
        Recommend next topics based on proficiency
        ISSUE: Doesn't validate user_proficiency is between 0-100
        ISSUE: No consideration for topic dependencies
        """
        recommended = []
        
        if user_proficiency < 50:
            recommended = ["basics", "fundamentals"]
        elif user_proficiency < 75:
            recommended = ["intermediate", "advanced-basics"]
        else:
            recommended = ["advanced", "expert"]
        
        # ISSUE: Doesn't filter out already completed topics
        return recommended
    
    def estimate_time_to_mastery(self, current_proficiency, target_proficiency=90):
        """
        Estimate time needed to reach target proficiency
        ISSUE: Returns hardcoded values regardless of learning rate
        ISSUE: Doesn't account for user's learning speed
        """
        gap = target_proficiency - current_proficiency
        
        # ISSUE: Linear assumption doesn't match real learning curves
        # This conflicts with adaptive learning principles
        hours_needed = gap * 2
        
        return {
            "estimated_hours": hours_needed,
            "confidence": 0.5,  # ISSUE: Always 50% confidence, should vary
            "last_updated": datetime.utcnow().isoformat()
        }
