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
from ..serializers import ToDoSerializer
from ..models import ToDo
    
@api_view(["POST"])
@authentication_classes([BearerTokenAuthentication])
@permission_classes([IsAuthenticated])
def create_to_do(request):
    try:
        request_data = request.data.copy()
        request_data["custom_user_id"] = request.user.id
        serializer = ToDoSerializer(data=request_data)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": status.HTTP_201_CREATED,
                "message": "To Do created successfully",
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
    
@api_view(["GET"])
@authentication_classes([BearerTokenAuthentication])
@permission_classes([IsAuthenticated])
def fetch_to_dos(request):
    try:
        page = int(request.GET.get('page'))
        page_size = int(request.GET.get('page_size'))
        query_param = request.GET.get("query", "").strip()
        is_overdue_param = request.GET.get("is_overdue")
        is_completed_param = request.GET.get("is_completed")

        to_dos = ToDo.objects.all()
        to_dos = to_dos.filter(custom_user_id=request.user.id)
        
        if query_param:
            to_dos = to_dos.filter(
                Q(title__icontains=query_param) |
                Q(description__icontains=query_param)
            )

        if is_overdue_param:
            is_overdue_param = is_overdue_param.lower() == "true"
            now = timezone.now()

            if is_overdue_param:
                to_dos = to_dos.filter(due_date__lt=now, is_completed=False)
            else:
                to_dos = to_dos.filter(
                    Q(due_date__gte=now) &
                    Q(is_completed=False)
                )

        if is_completed_param:
            is_completed_param = is_completed_param.lower() == "true"

            if is_completed_param:
                to_dos = to_dos.filter(is_completed=True)
            else:
                to_dos = to_dos.filter(is_completed=False)
        
        to_dos = to_dos.order_by("due_date")
        total_items = to_dos.count()
        start = (page - 1) * page_size
        end = start + page_size
        serializer = ToDoSerializer(to_dos[start:end], many=True)
        data = serializer.data

        return Response({
            "status": status.HTTP_200_OK,
            "message": "To Dos fetched successfully.",
            "total_item": total_items,
            "page": page,
            "page_size": page_size,
            "total_page": (total_items + page_size - 1) // page_size,
            "data": data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(["GET"])
@authentication_classes([BearerTokenAuthentication])
@permission_classes([IsAuthenticated])
def fetch_to_do(request, id):
    try:
        to_do = ToDo.objects.get(id=id, custom_user_id=request.user.id)
        to_do_serializer = ToDoSerializer(to_do)
        data = to_do_serializer.data

        return Response({
            "status": status.HTTP_200_OK,
            "message": "To Do fetched successfully.",
            "data": data,
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(["PUT"])
@authentication_classes([BearerTokenAuthentication])
@permission_classes([IsAuthenticated])
def update_to_do(request, id):
    try:
        try:
            to_do = ToDo.objects.get(id=id)
        except ToDo.DoesNotExist:
            return Response({
                "status": status.HTTP_404_NOT_FOUND,
                "message": "To Do not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        request_data = request.data.copy()
        
        serializer = ToDoSerializer(to_do, data=request_data, partial=True)
        
        if serializer.is_valid():
            updated_to_do = serializer.save()
            
            to_do_serializer = ToDoSerializer(instance=updated_to_do)
            
            return Response({
                "status": status.HTTP_200_OK,
                "message": "To Do updated successfully",
                "data": to_do_serializer.data,
            }, status=status.HTTP_200_OK)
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
    
@api_view(["DELETE"])
@authentication_classes([BearerTokenAuthentication])
@permission_classes([IsAuthenticated])
def delete_to_dos(request):
    try:
        ids = request.data.get('ids')
        
        if not isinstance(ids, list):
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "message": "ids must be an array"
            }, status=status.HTTP_400_BAD_REQUEST)

        if not ids:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "message": "No ids provided"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            ids_int = [int(i) for i in ids]
        except Exception:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "message": "All ids must be integers"
            }, status=status.HTTP_400_BAD_REQUEST)

        to_dos_qs = ToDo.objects.filter(id__in=ids_int)
        existing_ids = list(to_dos_qs.values_list('id', flat=True))
        ToDo.objects.filter(custom_user__id__in=existing_ids).delete()
        to_dos_qs.delete()

        return Response({
            "status": status.HTTP_200_OK,
            "message": f"{len(existing_ids)} To Dos deleted successfully",
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)