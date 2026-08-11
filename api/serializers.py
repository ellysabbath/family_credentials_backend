from rest_framework import serializers
from .models import Credential

class CredentialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Credential
        fields = [
            'id', 'name_of_field', 'data', 'data_type',
            'file_name', 'file_type', 'file_size', 'file_base64',
            'notes', 'tags', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.data_type == 'file':
            data['data'] = {
                'file_name': instance.file_name,
                'file_type': instance.file_type,
                'file_size': instance.file_size,
                'base64': instance.file_base64
            }
            # Remove individual file fields from representation
            data.pop('file_name', None)
            data.pop('file_type', None)
            data.pop('file_size', None)
            data.pop('file_base64', None)
        return data

    def create(self, validated_data):
        data_type = validated_data.get('data_type', 'text')
        
        if data_type == 'file':
            # Handle file data
            file_data = validated_data.pop('data', {})
            credential = Credential.objects.create(
                **validated_data,
                file_name=file_data.get('file_name', ''),
                file_type=file_data.get('file_type', ''),
                file_size=file_data.get('file_size', 0),
                file_base64=file_data.get('base64', '')
            )
        else:
            credential = Credential.objects.create(**validated_data)
        
        return credential

    def update(self, instance, validated_data):
        data_type = validated_data.get('data_type', instance.data_type)
        
        # Handle data update
        if 'data' in validated_data:
            data = validated_data.pop('data')
            if data_type == 'file' and isinstance(data, dict):
                instance.file_name = data.get('file_name', instance.file_name)
                instance.file_type = data.get('file_type', instance.file_type)
                instance.file_size = data.get('file_size', instance.file_size)
                instance.file_base64 = data.get('base64', instance.file_base64)
                instance.data = {}
            else:
                instance.data = data
        
        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance