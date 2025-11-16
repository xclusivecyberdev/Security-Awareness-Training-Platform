"""
Admin configuration for scenarios app.
"""
from django.contrib import admin
from .models import Scenario, ScenarioStep, ScenarioChoice, ScenarioAttempt


class ScenarioChoiceInline(admin.TabularInline):
    """Inline admin for scenario choices."""
    model = ScenarioChoice
    extra = 2


class ScenarioStepInline(admin.TabularInline):
    """Inline admin for scenario steps."""
    model = ScenarioStep
    extra = 1


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    """Admin for scenario."""
    list_display = ['title', 'scenario_type', 'difficulty_level', 'is_published']
    list_filter = ['scenario_type', 'difficulty_level', 'is_published']
    search_fields = ['title', 'description']
    inlines = [ScenarioStepInline]


@admin.register(ScenarioStep)
class ScenarioStepAdmin(admin.ModelAdmin):
    """Admin for scenario step."""
    list_display = ['scenario', 'title', 'order']
    list_filter = ['scenario']
    inlines = [ScenarioChoiceInline]


@admin.register(ScenarioAttempt)
class ScenarioAttemptAdmin(admin.ModelAdmin):
    """Admin for scenario attempt."""
    list_display = ['user', 'scenario', 'is_completed', 'score', 'started_at']
    list_filter = ['is_completed', 'scenario']
    search_fields = ['user__email', 'scenario__title']
