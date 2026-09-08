from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.pagination import PageNumberPagination
from django.db import models as django_models
from .models import Credential
from .serializers import CredentialSerializer

# Disable pagination completely
class NoPagination(PageNumberPagination):
    page_size = None  # No page size limit
    max_page_size = None  # No maximum

class CredentialViewSet(viewsets.ModelViewSet):
    queryset = Credential.objects.all()
    serializer_class = CredentialSerializer
    permission_classes = [AllowAny]
    pagination_class = None  # This removes pagination completely
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.query_params.get('q', '')
        if query:
            credentials = self.get_queryset().filter(
                django_models.Q(name_of_field__icontains=query) |
                django_models.Q(data__icontains=query) |
                django_models.Q(notes__icontains=query) |
                django_models.Q(tags__icontains=query)
            )
            serializer = self.get_serializer(credentials, many=True)
            return Response(serializer.data)
        return Response([])
    
    @action(detail=False, methods=['get'])
    def by_tag(self, request):
        tag = request.query_params.get('tag', '')
        if tag:
            credentials = self.get_queryset().filter(tags__icontains=tag)
            serializer = self.get_serializer(credentials, many=True)
            return Response(serializer.data)
        return Response([])
    
    @action(detail=False, methods=['delete'])
    def delete_all(self, request):
        """Delete all credentials"""
        count = self.get_queryset().count()
        self.get_queryset().delete()
        return Response({
            'message': f'Successfully deleted {count} credentials'
        })
    
    @action(detail=False, methods=['post'])
    def import_credentials(self, request):
        """Import multiple credentials"""
        data = request.data.get('credentials', [])
        if not data:
            return Response(
                {'error': 'No credentials provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        imported = []
        failed = []
        
        for cred_data in data:
            try:
                serializer = self.get_serializer(data=cred_data)
                if serializer.is_valid():
                    credential = serializer.save()
                    imported.append(credential.id)
                else:
                    failed.append({
                        'data': cred_data,
                        'errors': serializer.errors
                    })
            except Exception as e:
                failed.append({
                    'data': cred_data,
                    'error': str(e)
                })
        
        return Response({
            'imported': len(imported),
            'failed': len(failed),
            'failed_items': failed[:10]  # Limit to avoid huge response
        })
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get statistics about stored credentials"""
        total = self.get_queryset().count()
        by_type = {
            'text': self.get_queryset().filter(data_type='text').count(),
            'json': self.get_queryset().filter(data_type='json').count(),
            'file': self.get_queryset().filter(data_type='file').count(),
        }
        
        # Get all tags
        all_tags = []
        for cred in self.get_queryset():
            if cred.tags:
                all_tags.extend(cred.tags)
        
        tag_counts = {}
        for tag in all_tags:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Sort tags by count
        sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
        
        return Response({
            'total': total,
            'by_type': by_type,
            'tags': dict(sorted_tags[:10]),  # Top 10 tags
            'total_size': self._calculate_total_size()
        })
    
    def _calculate_total_size(self):
        """Calculate total size of stored files"""
        total_size = 0
        for cred in self.get_queryset().filter(data_type='file'):
            if cred.file_size:
                total_size += cred.file_size
        return total_size
    
    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """Duplicate a credential"""
        original = self.get_object()
        
        # Create a copy
        duplicate_data = {
            'name_of_field': f"{original.name_of_field} (Copy)",
            'data': original.data,
            'data_type': original.data_type,
            'file_name': original.file_name,
            'file_type': original.file_type,
            'file_size': original.file_size,
            'file_base64': original.file_base64,
            'notes': original.notes,
            'tags': original.tags,
        }
        
        serializer = self.get_serializer(data=duplicate_data)
        if serializer.is_valid():
            credential = serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)