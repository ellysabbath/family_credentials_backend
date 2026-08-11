from django.db import models

class Credential(models.Model):
    DATA_TYPE_CHOICES = [
        ('text', 'Text'),
        ('json', 'JSON'),
        ('file', 'File'),
    ]
    
    name_of_field = models.CharField(max_length=255)
    data = models.JSONField(default=dict)
    data_type = models.CharField(max_length=10, choices=DATA_TYPE_CHOICES, default='text')
    
    # File fields stored as base64 in database
    file_name = models.CharField(max_length=255, blank=True, null=True)
    file_type = models.CharField(max_length=100, blank=True, null=True)
    file_size = models.BigIntegerField(default=0)
    file_base64 = models.TextField(blank=True, null=True)
    
    notes = models.TextField(blank=True, null=True)
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'credentials'
        ordering = ['-updated_at']

    def __str__(self):
        return self.name_of_field

    def get_data(self):
        if self.data_type == 'file':
            return {
                'file_name': self.file_name,
                'file_type': self.file_type,
                'file_size': self.file_size,
                'base64': self.file_base64
            }
        return self.data

    def set_file_data(self, file_data):
        """Set file data from dictionary"""
        if isinstance(file_data, dict):
            self.file_name = file_data.get('file_name', '')
            self.file_type = file_data.get('file_type', '')
            self.file_size = file_data.get('file_size', 0)
            self.file_base64 = file_data.get('base64', '')