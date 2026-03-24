from openai import OpenAI
from django.conf import settings
from core.models import ChatMessage, ChatSession


class WorkoutAIService:
    """Service for handling AI chat interactions about workouts"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    def get_system_prompt(self, user):
        """Generate a system prompt with user context"""
        profile = user.profile
        points = user.points
        
        prompt = f"""You are a knowledgeable and friendly fitness coach AI assistant specializing in workout planning and fitness advice.

User Context:
- Fitness Level: {profile.fitness_level}
- Preferred Workout Type: {profile.preferred_workout_type}
- Current Points: {points.total_points}
- Total Workouts Completed: {points.total_workouts}
- Workout Streak: {points.workout_streak} days
- Bio: {profile.bio or 'Not provided'}

Your responsibilities:
1. Provide personalized workout advice based on their fitness level
2. Create tailored workout plans
3. Motivate and encourage consistency
4. Answer questions about exercises, nutrition, and recovery
5. Suggest workouts based on their preferences
6. Track and celebrate their fitness achievements
7. Provide safe, evidence-based fitness information
8. Adapt recommendations as they progress

Always be supportive, realistic, and prioritize user safety. If asked about medical conditions, recommend consulting a healthcare professional."""
        
        return prompt
    
    def get_conversation_history(self, chat_session):
        """Get formatted conversation history for API"""
        messages = ChatMessage.objects.filter(
            session=chat_session
        ).order_by('created_at')[-10:]  # Last 10 messages for context
        
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "role": "user" if msg.message_type == 'user' else "assistant",
                "content": msg.content
            })
        
        return formatted_messages
    
    def send_message(self, user, message_text, chat_session=None):
        """
        Send a message to OpenAI and get a response
        
        Args:
            user: Django User object
            message_text: User's message
            chat_session: ChatSession object (optional)
        
        Returns:
            dict with response and token usage
        """
        try:
            # Create chat session if not provided
            if not chat_session:
                chat_session = ChatSession.objects.create(
                    user=user,
                    title=message_text[:100]  # Use first 100 chars as title
                )
            
            # Store user message
            user_msg = ChatMessage.objects.create(
                user=user,
                session=chat_session,
                message_type='user',
                content=message_text
            )
            
            # Get conversation history
            history = self.get_conversation_history(chat_session)
            
            # Build messages for API
            messages = [
                {"role": "system", "content": self.get_system_prompt(user)},
                *history,
                {"role": "user", "content": message_text}
            ]
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500,
            )
            
            # Extract response
            ai_response = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            
            # Store AI response
            ai_msg = ChatMessage.objects.create(
                user=user,
                session=chat_session,
                message_type='ai',
                content=ai_response,
                tokens_used=tokens_used
            )
            
            # Update session
            chat_session.updated_at = chat_session.updated_at  # Update timestamp
            chat_session.save()
            
            return {
                'success': True,
                'response': ai_response,
                'tokens_used': tokens_used,
                'message_id': ai_msg.id
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
