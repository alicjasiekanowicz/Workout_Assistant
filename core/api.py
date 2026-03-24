from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from core.models import UserProfile, UserPoints, ChatMessage, ChatSession
from core.services import WorkoutAIService


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Login endpoint that accepts username and password.
    Returns an authentication token.
    
    POST /api/auth/login/
    {
        "username": "user",
        "password": "pass"
    }
    """
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response(
            {'error': 'Username and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(username=username, password=password)
    
    if user is None:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    token, created = Token.objects.get_or_create(user=user)
    
    return Response({
        'token': token.key,
        'user_id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Register a new user.
    
    POST /api/auth/register/
    {
        "username": "newuser",
        "email": "user@example.com",
        "password": "securepass",
        "first_name": "John",
        "last_name": "Doe"
    }
    """
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    first_name = request.data.get('first_name', '')
    last_name = request.data.get('last_name', '')

    if not username or not email or not password:
        return Response(
            {'error': 'Username, email, and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {'error': 'Username already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name
    )

    # Create user profile and points records
    UserProfile.objects.create(user=user)
    UserPoints.objects.create(user=user)

    token, created = Token.objects.get_or_create(user=user)

    return Response({
        'token': token.key,
        'user_id': user.id,
        'username': user.username,
        'email': user.email,
        'message': 'User registered successfully'
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def user_profile(request):
    """
    Get current user profile information.
    Requires authentication token.
    
    GET /api/user/profile/
    Headers: Authorization: Token YOUR_TOKEN_HERE
    """
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)
    points, _ = UserPoints.objects.get_or_create(user=user)

    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'profile': {
            'bio': profile.bio,
            'fitness_level': profile.fitness_level,
            'preferred_workout_type': profile.preferred_workout_type,
        },
        'points': {
            'total_points': points.total_points,
            'workout_streak': points.workout_streak,
            'total_workouts': points.total_workouts,
            'total_calories_burned': points.total_calories_burned,
        }
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
def logout(request):
    """
    Logout user by deleting their token.
    Requires authentication token.
    
    POST /api/auth/logout/
    Headers: Authorization: Token YOUR_TOKEN_HERE
    """
    request.user.auth_token.delete()
    return Response(
        {'message': 'Logged out successfully'},
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
def chat_message(request):
    """
    Send a message to the AI workout coach.
    Requires authentication token.
    
    POST /api/chat/message/
    Headers: Authorization: Token YOUR_TOKEN_HERE
    
    {
        "message": "What's a good workout for chest?",
        "session_id": 1  (optional)
    }
    """
    user = request.user
    message_text = request.data.get('message')
    session_id = request.data.get('session_id')

    if not message_text:
        return Response(
            {'error': 'Message is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Get or create chat session
    chat_session = None
    if session_id:
        try:
            chat_session = ChatSession.objects.get(id=session_id, user=user)
        except ChatSession.DoesNotExist:
            pass

    # Get AI response
    ai_service = WorkoutAIService()
    result = ai_service.send_message(user, message_text, chat_session)

    if result['success']:
        return Response({
            'response': result['response'],
            'tokens_used': result['tokens_used'],
            'message_id': result['message_id']
        }, status=status.HTTP_200_OK)
    else:
        return Response(
            {'error': result['error']},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def chat_history(request):
    """
    Get chat history for user.
    Requires authentication token.
    
    GET /api/chat/history/?session_id=1&limit=50
    Headers: Authorization: Token YOUR_TOKEN_HERE
    """
    user = request.user
    session_id = request.query_params.get('session_id')
    limit = int(request.query_params.get('limit', 50))

    query = ChatMessage.objects.filter(user=user)

    if session_id:
        try:
            chat_session = ChatSession.objects.get(id=session_id, user=user)
            # Filter messages related to this session (could enhance this)
        except ChatSession.DoesNotExist:
            return Response(
                {'error': 'Chat session not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    messages = query.order_by('-created_at')[:limit]

    data = [{
        'id': msg.id,
        'message_type': msg.message_type,
        'content': msg.content,
        'tokens_used': msg.tokens_used,
        'created_at': msg.created_at
    } for msg in reversed(messages)]

    return Response(data, status=status.HTTP_200_OK)


@api_view(['GET'])
def chat_sessions(request):
    """
    Get all chat sessions for user.
    Requires authentication token.
    
    GET /api/chat/sessions/
    Headers: Authorization: Token YOUR_TOKEN_HERE
    """
    user = request.user
    sessions = ChatSession.objects.filter(user=user).order_by('-updated_at')

    data = [{
        'id': session.id,
        'title': session.title,
        'started_at': session.started_at,
        'updated_at': session.updated_at,
        'is_active': session.is_active
    } for session in sessions]

    return Response(data, status=status.HTTP_200_OK)


@api_view(['POST'])
def create_chat_session(request):
    """
    Create a new chat session.
    Requires authentication token.
    
    POST /api/chat/sessions/
    Headers: Authorization: Token YOUR_TOKEN_HERE
    
    {
        "title": "Chest Day Workout"
    }
    """
    user = request.user
    title = request.data.get('title', 'New Chat')

    session = ChatSession.objects.create(user=user, title=title)

    return Response({
        'id': session.id,
        'title': session.title,
        'started_at': session.started_at,
        'updated_at': session.updated_at
    }, status=status.HTTP_201_CREATED)
