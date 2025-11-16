"""
Serializers for quizzes.
"""
from rest_framework import serializers
from .models import Quiz, Question, Answer, QuizAttempt, QuestionResponse


class AnswerSerializer(serializers.ModelSerializer):
    """Serializer for answer model."""

    class Meta:
        model = Answer
        fields = ['id', 'answer_text', 'order']
        # Don't expose is_correct in normal serialization


class AnswerWithCorrectSerializer(serializers.ModelSerializer):
    """Serializer for answer with correct flag (for results)."""

    class Meta:
        model = Answer
        fields = ['id', 'answer_text', 'is_correct', 'order']


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for question model."""

    answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'question_type', 'question_text',
            'order', 'points', 'answers'
        ]


class QuestionWithExplanationSerializer(serializers.ModelSerializer):
    """Serializer for question with explanation (for results)."""

    answers = AnswerWithCorrectSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'question_type', 'question_text',
            'explanation', 'order', 'points', 'answers'
        ]


class QuizSerializer(serializers.ModelSerializer):
    """Serializer for quiz model."""

    questions = QuestionSerializer(many=True, read_only=True)
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = [
            'id', 'title', 'description', 'passing_score',
            'time_limit', 'max_attempts', 'randomize_questions',
            'show_correct_answers', 'completion_points',
            'is_published', 'questions', 'question_count',
            'created_at'
        ]

    def get_question_count(self, obj):
        return obj.questions.count()


class QuizListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for quiz list."""

    question_count = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = [
            'id', 'title', 'description', 'passing_score',
            'time_limit', 'max_attempts', 'completion_points',
            'question_count'
        ]

    def get_question_count(self, obj):
        return obj.questions.count()


class QuestionResponseSerializer(serializers.ModelSerializer):
    """Serializer for question response."""

    class Meta:
        model = QuestionResponse
        fields = [
            'id', 'question', 'selected_answers',
            'text_response', 'is_correct', 'points_earned'
        ]
        read_only_fields = ['is_correct', 'points_earned']


class QuizAttemptSerializer(serializers.ModelSerializer):
    """Serializer for quiz attempt."""

    quiz = QuizListSerializer(read_only=True)
    responses = QuestionResponseSerializer(many=True, read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            'id', 'quiz', 'score', 'passed',
            'started_at', 'completed_at', 'time_spent',
            'responses'
        ]
        read_only_fields = ['score', 'passed', 'started_at', 'completed_at']


class SubmitAnswerSerializer(serializers.Serializer):
    """Serializer for submitting an answer."""

    question_id = serializers.IntegerField()
    selected_answers = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=[]
    )
    text_response = serializers.CharField(required=False, default='')
