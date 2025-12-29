from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import AllowAny
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Q
from ..middlewares.authentications import BearerTokenAuthentication
from ..middlewares.permissions import IsSuperUser
from ..serializers import ExperimentSerializer, ExperimentCreateSerializer
from ..models import Experiment
    
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def create_experiment(request):
    try:
        request_data = request.data.copy()
        serializer = ExperimentCreateSerializer(data=request_data)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": status.HTTP_201_CREATED,
                "message": "Experiment created successfully",
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "message": "Validation error",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

    except Exception as e:
        return Response({
            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def fetch_experiments(request):
    try:
        name = request.data.get("name")
        category = request.data.get("category")
        
        experiments = Experiment.objects.all()
    
        if name:
            experiments = experiments.filter(Q(name__icontains=name))

        if category:
            experiments = experiments.filter(Q(category__icontains=category))

        experiments = experiments.order_by("name")
        serializer = ExperimentSerializer(experiments, many=True, context={"request": request})
        data = serializer.data

        return Response({
            "status": status.HTTP_200_OK,
            "message": "Experiments fetched successfully.",
            "data": data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def fetch_categories(request):
    try:
        categories = []
        for value, label in Experiment.CATEGORY_CHOICES:
            categories.append({
                "value": value,
                "label": label
            })

        return Response({
            "status": status.HTTP_200_OK,
            "message": "Categories fetched successfully.",
            "data": categories
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)