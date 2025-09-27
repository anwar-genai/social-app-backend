"""
Serializers for the users app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import UserProfile, Follow

User = get_user_model()


class UserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for user creation with password confirmation.
    """
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = (
            'id', 'email', 'username', 'first_name', 'last_name',
            'password', 'password_confirm'
        )
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        # Create user profile
        UserProfile.objects.create(user=user)
        
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile information.
    """
    class Meta:
        model = UserProfile
        fields = (
            'bio', 'avatar', 'birth_date', 'location', 'website',
            'privacy_level', 'followers_count', 'following_count',
            'created_at', 'updated_at'
        )
        read_only_fields = ('followers_count', 'following_count', 'created_at', 'updated_at')


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user information with profile.
    """
    profile = UserProfileSerializer(read_only=True)
    is_following = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = (
            'id', 'email', 'username', 'first_name', 'last_name',
            'date_joined', 'is_verified', 'profile', 'is_following'
        )
        read_only_fields = ('id', 'date_joined', 'is_verified')
    
    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Follow.objects.filter(
                follower=request.user,
                following=obj
            ).exists()
        return False


class FollowSerializer(serializers.ModelSerializer):
    """
    Serializer for follow relationships.
    """
    follower = UserSerializer(read_only=True)
    following = UserSerializer(read_only=True)
    
    class Meta:
        model = Follow
        fields = ('id', 'follower', 'following', 'created_at')
        read_only_fields = ('id', 'created_at')


class FollowActionSerializer(serializers.Serializer):
    """
    Serializer for follow/unfollow actions.
    """
    user_id = serializers.IntegerField()
    
    def validate_user_id(self, value):
        try:
            user = User.objects.get(id=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User does not exist.")
        
        request = self.context.get('request')
        if request and request.user.id == value:
            raise serializers.ValidationError("Cannot follow yourself.")
        
        return value
