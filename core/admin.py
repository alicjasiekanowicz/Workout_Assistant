from django.contrib import admin
from .models import (
    UserProfile, WorkoutPlan, WorkoutSession, UserPoints,
    PointTransaction, ChatMessage, ChatSession
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'fitness_level', 'preferred_workout_type', 'created_at')
    list_filter = ('fitness_level', 'preferred_workout_type', 'created_at')
    search_fields = ('user__username', 'user__email')


@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'start_date', 'end_date', 'difficulty', 'is_active')
    list_filter = ('is_active', 'difficulty', 'start_date')
    search_fields = ('title', 'user__username')
    date_hierarchy = 'start_date'


@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'duration_minutes', 'calories_burned', 'is_completed')
    list_filter = ('is_completed', 'date')
    search_fields = ('user__username', 'exercises_done')
    date_hierarchy = 'date'


@admin.register(UserPoints)
class UserPointsAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_points', 'workout_streak', 'total_workouts')
    list_filter = ('updated_at',)
    search_fields = ('user__username',)
    readonly_fields = ('total_points', 'updated_at')


@admin.register(PointTransaction)
class PointTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'points', 'reason', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'reason')
    date_hierarchy = 'created_at'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'message_type', 'tokens_used', 'created_at')
    list_filter = ('message_type', 'created_at')
    search_fields = ('user__username', 'content')
    date_hierarchy = 'created_at'


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'is_active', 'started_at', 'updated_at')
    list_filter = ('is_active', 'updated_at')
    search_fields = ('user__username', 'title')
    date_hierarchy = 'started_at'
