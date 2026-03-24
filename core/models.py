from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    """Extended user profile for additional workout data"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    fitness_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('professional', 'Professional'),
        ],
        default='beginner'
    )
    preferred_workout_type = models.CharField(
        max_length=50,
        choices=[
            ('strength', 'Strength Training'),
            ('cardio', 'Cardio'),
            ('flexibility', 'Flexibility'),
            ('mixed', 'Mixed'),
        ],
        default='mixed'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


class WorkoutPlan(models.Model):
    """Workout plans/schedules for users"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_plans')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    exercises = models.TextField(help_text="Comma-separated list of exercises")
    difficulty = models.CharField(
        max_length=20,
        choices=[
            ('easy', 'Easy'),
            ('medium', 'Medium'),
            ('hard', 'Hard'),
        ],
        default='medium'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.title} - {self.user.username}"


class WorkoutSession(models.Model):
    """Individual workout sessions completed by users"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_sessions')
    plan = models.ForeignKey(WorkoutPlan, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField(default=timezone.now)
    exercises_done = models.TextField(help_text="Exercises completed in this session")
    duration_minutes = models.IntegerField()
    calories_burned = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    is_completed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"Workout - {self.user.username} on {self.date}"


class UserPoints(models.Model):
    """Gamification: track user points and achievements"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='points')
    total_points = models.IntegerField(default=0)
    workout_streak = models.IntegerField(default=0)
    last_workout_date = models.DateField(null=True, blank=True)
    total_workouts = models.IntegerField(default=0)
    total_calories_burned = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "User Points"

    def __str__(self):
        return f"{self.user.username} - {self.total_points} points"

    def add_points(self, points, reason=""):
        """Add points to user account"""
        self.total_points += points
        self.save()
        PointTransaction.objects.create(
            user=self.user,
            points=points,
            reason=reason
        )


class PointTransaction(models.Model):
    """Track point transactions for history"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='point_transactions')
    points = models.IntegerField()
    reason = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.points} points"


class ChatMessage(models.Model):
    """Store conversation history with AI"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    session = models.ForeignKey('ChatSession', null=True, blank=True, on_delete=models.CASCADE, related_name='messages')
    message_type = models.CharField(
        max_length=20,
        choices=[
            ('user', 'User Message'),
            ('ai', 'AI Response'),
        ]
    )
    content = models.TextField()
    tokens_used = models.IntegerField(default=0, help_text="Number of tokens used for OpenAI API")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username} - {self.message_type}"


class ChatSession(models.Model):
    """Group chat messages into sessions"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    title = models.CharField(max_length=200, default="Chat")
    started_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"
