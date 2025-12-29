from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import ToDo, Experiment, ExperimentImage

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    is_superuser = serializers.BooleanField(default=False, required=False)
    username = serializers.CharField(required=False)
    
    class Meta(object):
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_superuser', 'is_active', 'date_joined']

    # def get_image_url(self, obj):
    #     if obj.image:
    #         request = self.context.get('request')
    #         if request is not None:
    #             return request.build_absolute_uri(obj.image.url)
    #         return obj.image.url
    #     return None
    
    # def to_representation(self, instance):
    #     representation = super().to_representation(instance)
    #     representation.pop('image', None)
    #     representation['image'] = representation.pop('image_url')
    #     return representation
    
class ToDoSerializer(serializers.ModelSerializer):
    custom_user = UserSerializer(read_only=True)
    custom_user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='custom_user', write_only=True, required=False)

    class Meta:
        model = ToDo
        fields = ['id', 'custom_user', 'custom_user_id', 'title', 'description', 'is_completed', 'due_date', 'created_at', 'updated_at']

class ExperimentImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = ExperimentImage
        fields = ["url", "name"]

    def get_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

class ExperimentSerializer(serializers.ModelSerializer):
    image = ExperimentImageSerializer(source="experiment_images", read_only=True)


    class Meta:
        model = Experiment
        fields = ["id", "name", "category", "image"]

class ExperimentCreateSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(write_only=True, required=False)
    image_name = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Experiment
        fields = ["id", "name", "category", "image", "image_name"]

    def create(self, validated_data):
        image_file = validated_data.pop("image", None)
        image_name = validated_data.pop("image_name", "default")

        experiment = Experiment.objects.create(**validated_data)

        if image_file:
            ExperimentImage.objects.create(
                experiment=experiment,
                image=image_file,
                name=image_name
            )

        return experiment