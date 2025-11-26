from flask import Blueprint, request, jsonify
import redis
from performance_tracker import PerformanceTracker
from difficulty_engine import AdaptiveDifficultyEngine
import logging

logger = logging.getLogger(__name__)

performance_bp = Blueprint('performance', __name__, url_prefix='/api/v1/performance')
recommendations_bp = Blueprint('recommendations', __name__, url_prefix='/api/v1/recommendations')
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/v1/analytics')

# Initialize services
redis_client = redis.Redis(host='localhost', port=6379, db=0)
tracker = PerformanceTracker(redis_client)
engine = AdaptiveDifficultyEngine()

@performance_bp.route('/record', methods=['POST'])
def record_performance():
    """Record user performance"""
    data = request.json
    user_id = data.get('user_id')
    topic_id = data.get('topic_id')
    score = data.get('score')
    time_spent = data.get('time_spent')
    
    # ISSUE: No input validation
    # ISSUE: No error handling for missing fields
    tracker.record_performance(user_id, topic_id, score, time_spent)
    
    return jsonify({"status": "success"}), 201

@recommendations_bp.route('/next-topic/<user_id>', methods=['GET'])
def get_next_topic(user_id):
    """Get next recommended topic"""
    # ISSUE: Doesn't validate user_id format
    proficiency = tracker.calculate_user_proficiency(user_id)
    topics = engine.get_recommended_topics(proficiency, [])
    
    # ISSUE: No caching of recommendations
    # ISSUE: Doesn't check if user has access to recommended topics
    return jsonify({
        "user_id": user_id,
        "current_proficiency": proficiency,
        "recommended_topics": topics
    }), 200

@recommendations_bp.route('/difficulty/<user_id>/<topic_id>', methods=['GET'])
def get_difficulty_adjustment(user_id, topic_id):
    """Get difficulty adjustment for topic"""
    current_score = request.args.get('current_score', 0, type=int)
    current_difficulty = request.args.get('current_difficulty', 'medium')
    
    # ISSUE: Doesn't fetch actual performance history
    next_difficulty = engine.calculate_next_difficulty(current_score, current_difficulty, 1)
    
    return jsonify({
        "next_difficulty": next_difficulty,
        "recommended_action": "continue" if current_score >= 70 else "review"
    }), 200

@analytics_bp.route('/user-progress/<user_id>', methods=['GET'])
def get_user_progress(user_id):
    """Get user progress analytics"""
    # ISSUE: No pagination for large datasets
    # ISSUE: No time range filtering
    proficiency = tracker.calculate_user_proficiency(user_id)
    time_to_mastery = engine.estimate_time_to_mastery(proficiency)
    
    return jsonify({
        "user_id": user_id,
        "current_proficiency": proficiency,
        "time_to_mastery": time_to_mastery,
        "version": "1.0"  # ISSUE: Version should come from config
    }), 200
