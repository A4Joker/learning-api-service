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
    
    # FIX: Added input validation
    if not user_id or not topic_id:
        return jsonify({"error": "Missing required fields"}), 400
    
    if score is None or time_spent is None:
        return jsonify({"error": "Missing score or time_spent"}), 400

    if not isinstance(score, (int, float)) or not isinstance(time_spent, (int, float)):
        return jsonify({"error": "score and time_spent must be numbers"}), 400

    tracker.record_performance(user_id, topic_id, score, time_spent)
    
    return jsonify({"status": "success"}), 201

@recommendations_bp.route('/next-topic/<user_id>', methods=['GET'])
def get_next_topic(user_id):
    """Get next recommended topic"""
    # FIX: Added user_id validation
    if not user_id or not isinstance(user_id, str):
        return jsonify({"error": "Invalid user_id"}), 400
    
    proficiency = tracker.calculate_user_proficiency(user_id)
    topics = engine.get_recommended_topics(proficiency, [])
    
    return jsonify({
        "user_id": user_id,
        "current_proficiency": proficiency,
        "recommended_topics": topics
    }), 200

@recommendations_bp.route('/difficulty/<user_id>/<topic_id>', methods=['GET'])
def get_difficulty_adjustment(user_id, topic_id):
    """Get difficulty adjustment for topic"""
    # FIX: Added parameter validation
    if not user_id or not topic_id:
        return jsonify({"error": "Invalid parameters"}), 400
    
    current_score = request.args.get('current_score', 0, type=int)
    current_difficulty = request.args.get('current_difficulty', 'medium')
    attempts = request.args.get('attempts', 1, type=int)
    
    # FIX: Improved difficulty calculation with attempts
    next_difficulty = engine.calculate_next_difficulty(current_score, current_difficulty, attempts)
    
    return jsonify({
        "next_difficulty": next_difficulty,
        "recommended_action": "continue" if current_score >= 70 else "review",
        "topic_id": topic_id  # FIX: Include topic_id in response
    }), 200

@analytics_bp.route('/user-progress/<user_id>', methods=['GET'])
def get_user_progress(user_id):
    """Get user progress analytics"""
    # FIX: Added user_id validation
    if not user_id or not isinstance(user_id, str):
        return jsonify({"error": "Invalid user_id"}), 400
    
    proficiency = tracker.calculate_user_proficiency(user_id)
    time_to_mastery = engine.estimate_time_to_mastery(proficiency)
    
    return jsonify({
        "user_id": user_id,
        "current_proficiency": proficiency,
        "time_to_mastery": time_to_mastery,
        "version": "1.1"  # FIX: Updated version
    }), 200
