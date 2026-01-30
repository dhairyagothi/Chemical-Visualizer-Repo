from django.db import models
from django.contrib.auth.models import User


class Dataset(models.Model):
    """
    Model to store uploaded CSV datasets with their summary statistics.
    Stores the last 5 uploaded datasets per user.
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='datasets'
    )
    file = models.FileField(upload_to='datasets/')
    file_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    summary = models.JSONField(default=dict)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.file_name} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
    
    @classmethod
    def cleanup_old_datasets(cls, user, max_count=5):
        """
        Delete oldest datasets if user has more than max_count datasets.
        """
        user_datasets = cls.objects.filter(user=user).order_by('-uploaded_at')
        if user_datasets.count() > max_count:
            # Get IDs of datasets to delete
            datasets_to_delete = user_datasets[max_count:]
            for dataset in datasets_to_delete:
                # Delete the file from storage
                if dataset.file:
                    dataset.file.delete(save=False)
                dataset.delete()
