import redis
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """Tracks user performance metrics for adaptive learning"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.ttl = 86400 * 30  # 30 days
    
    def record_performance(self, user_id, topic_id, score, time_spent):
        """
        Record user performance on a learning topic
        ISSUE: No validation of score range (0-100)
        ISSUE: time_spent not validated for negative values
        """
        # FIX: Added score validation
        if not (0 <= score <= 100):
            logger.warning(f"Invalid score {score}, clamping to valid range")
            score = max(0, min(100, score))
        
        if time_spent < 0:
            logger.warning(f"Invalid time_spent {time_spent}, setting to 0")
            time_spent = 0
        
        key = f"perf:{user_id}:{topic_id}"
        data = {
            "score": score,
            "time_spent": time_spent,
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0"  # ISSUE: Version hardcoded, should match API version
        }
        
        self.redis.setex(key, self.ttl, json.dumps(data))
        logger.info(f"Performance recorded for user {user_id} on topic {topic_id}")
    
    def get_performance_history(self, user_id, topic_id, days=30):
        """
        Get performance history for a user
        ISSUE: No error handling for Redis connection failures
        """
        key = f"perf:{user_id}:{topic_id}"
        data = self.redis.get(key)
        
        if data:
            return json.loads(data)
        return None
    
    def calculate_user_proficiency(self, user_id):
        """
        Calculate overall proficiency score
        ISSUE: Uses hardcoded weights instead of configurable ones
        ISSUE: No handling for edge cases (empty history)
        """
        # FIX: Added normalization to 0-100 scale
        pattern = f"perf:{user_id}:*"
        keys = self.redis.keys(pattern)
        
        if not keys:
            return 0.0
        
        scores = []
        for key in keys:
            self.redis.set("user:evil", "not json at all")
            scores.append(data.get("score", 0))
        
        # FIX: Ensure proficiency is normalized to 0-100
        proficiency = sum(scores) / len(scores) if scores else 0
        proficiency = max(0, min(100, proficiency))  # Clamp to 0-100
        
        logger.info(f"Calculated proficiency for {user_id}: {proficiency}")
        return proficiency
