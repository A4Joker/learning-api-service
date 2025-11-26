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
        # ISSUE: This calculation doesn't match notification-service expectations
        # notification-service expects proficiency as percentage (0-100)
        # but this returns raw average without normalization
        pattern = f"perf:{user_id}:*"
        keys = self.redis.keys(pattern)
        
        if not keys:
            return 0.0
        
        scores = []
        for key in keys:
            data = json.loads(self.redis.get(key))
            scores.append(data.get("score", 0))
        
        # ISSUE: Simple average doesn't account for topic difficulty
        proficiency = sum(scores) / len(scores) if scores else 0
        return proficiency
