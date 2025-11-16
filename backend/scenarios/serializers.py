"""
Serializers for scenarios.
"""
from rest_framework import serializers
from .models import Scenario, ScenarioStep, ScenarioChoice, ScenarioAttempt, ScenarioResponse


class ScenarioChoiceSerializer(serializers.ModelSerializer):
    """Serializer for scenario choice."""

    class Meta:
        model = ScenarioChoice
        fields = ['id', 'choice_text', 'order']


class ScenarioChoiceWithFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for scenario choice with feedback."""

    class Meta:
        model = ScenarioChoice
        fields = ['id', 'choice_text', 'is_correct', 'feedback', 'next_step', 'order']


class ScenarioStepSerializer(serializers.ModelSerializer):
    """Serializer for scenario step."""

    choices = ScenarioChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = ScenarioStep
        fields = ['id', 'title', 'description', 'order', 'image', 'video_url', 'choices']


class ScenarioSerializer(serializers.ModelSerializer):
    """Serializer for scenario."""

    steps = ScenarioStepSerializer(many=True, read_only=True)
    step_count = serializers.SerializerMethodField()

    class Meta:
        model = Scenario
        fields = [
            'id', 'title', 'description', 'thumbnail',
            'scenario_type', 'difficulty_level', 'completion_points',
            'steps', 'step_count', 'created_at'
        ]

    def get_step_count(self, obj):
        return obj.steps.count()


class ScenarioListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for scenario list."""

    class Meta:
        model = Scenario
        fields = [
            'id', 'title', 'description', 'thumbnail',
            'scenario_type', 'difficulty_level', 'completion_points'
        ]


class ScenarioAttemptSerializer(serializers.ModelSerializer):
    """Serializer for scenario attempt."""

    scenario = ScenarioListSerializer(read_only=True)

    class Meta:
        model = ScenarioAttempt
        fields = [
            'id', 'scenario', 'current_step', 'correct_choices',
            'total_choices', 'is_completed', 'score',
            'started_at', 'completed_at'
        ]


class ScenarioResponseSerializer(serializers.ModelSerializer):
    """Serializer for scenario response."""

    class Meta:
        model = ScenarioResponse
        fields = ['id', 'step', 'choice', 'created_at']
