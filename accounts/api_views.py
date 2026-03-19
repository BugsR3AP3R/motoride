from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers


class UserSerializer(serializers.Serializer):
    id         = serializers.IntegerField()
    phone      = serializers.CharField()
    first_name = serializers.CharField()
    last_name  = serializers.CharField()
    role       = serializers.CharField()
    is_verified= serializers.BooleanField()
    credits    = serializers.IntegerField()
    rating     = serializers.FloatField()
    total_rides= serializers.IntegerField()


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class ProfileUpdateView(APIView):
    def patch(self, request):
        user = request.user
        for field in ('first_name', 'last_name'):
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()
        return Response(UserSerializer(user).data)
