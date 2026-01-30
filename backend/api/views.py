from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth.models import User
from django.http import HttpResponse
import pandas as pd

from .models import Dataset
from .serializers import (
    UserSerializer, 
    DatasetSerializer, 
    DatasetDetailSerializer,
    FileUploadSerializer
)
from .utils import process_csv, get_equipment_stats_by_type
from .pdf_generator import generate_pdf_report


class RegisterView(generics.CreateAPIView):
    """
    User registration endpoint.
    POST /api/auth/register/
    """
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer


class UploadCSVView(APIView):
    """
    CSV file upload endpoint.
    POST /api/upload/
    """
    parser_classes = (MultiPartParser, FormParser)
    
    def post(self, request):
        serializer = FileUploadSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = serializer.validated_data['file']
        
        try:
            # Read file content and process
            file_content = uploaded_file.read().decode('utf-8')
            uploaded_file.seek(0)  # Reset file pointer for saving
            
            summary, records = process_csv(file_content=file_content)
            
            # Get equipment stats by type
            equipment_stats = {}
            try:
                df = pd.read_csv(pd.io.common.StringIO(file_content))
                df.columns = df.columns.str.strip()
                if 'Type' in df.columns:
                    for eq_type in df['Type'].unique():
                        type_df = df[df['Type'] == eq_type]
                        equipment_stats[eq_type] = {
                            'count': int(len(type_df)),
                            'avg_flowrate': round(float(type_df['Flowrate'].mean()), 2) if 'Flowrate' in df.columns else None,
                            'avg_pressure': round(float(type_df['Pressure'].mean()), 2) if 'Pressure' in df.columns else None,
                            'avg_temperature': round(float(type_df['Temperature'].mean()), 2) if 'Temperature' in df.columns else None,
                        }
                summary['equipment_stats_by_type'] = equipment_stats
            except Exception:
                pass
            
            # Create dataset record
            dataset = Dataset.objects.create(
                user=request.user,
                file=uploaded_file,
                file_name=uploaded_file.name,
                summary=summary
            )
            
            # Cleanup old datasets (keep only last 5)
            Dataset.cleanup_old_datasets(request.user, max_count=5)
            
            return Response({
                'id': dataset.id,
                'file_name': dataset.file_name,
                'uploaded_at': dataset.uploaded_at,
                'summary': summary,
                'data': records
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {'error': f'Failed to process CSV file: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )


class HistoryView(generics.ListAPIView):
    """
    Get upload history (last 5 datasets).
    GET /api/history/
    """
    serializer_class = DatasetSerializer
    
    def get_queryset(self):
        return Dataset.objects.filter(user=self.request.user)[:5]


class DatasetDetailView(generics.RetrieveAPIView):
    """
    Get details of a specific dataset.
    GET /api/datasets/<id>/
    """
    serializer_class = DatasetDetailSerializer
    
    def get_queryset(self):
        return Dataset.objects.filter(user=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        
        # Also include the data records
        try:
            if instance.file:
                instance.file.seek(0)
                _, records = process_csv(file_content=instance.file.read().decode('utf-8'))
            else:
                records = []
        except Exception:
            records = []
        
        response_data = serializer.data
        response_data['data'] = records
        
        return Response(response_data)


class DatasetDeleteView(generics.DestroyAPIView):
    """
    Delete a specific dataset.
    DELETE /api/datasets/<id>/
    """
    def get_queryset(self):
        return Dataset.objects.filter(user=self.request.user)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Delete the file from storage
        if instance.file:
            instance.file.delete(save=False)
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class GenerateReportView(APIView):
    """
    Generate PDF report for a dataset.
    GET /api/report/<id>/
    """
    def get(self, request, pk):
        try:
            dataset = Dataset.objects.get(pk=pk, user=request.user)
        except Dataset.DoesNotExist:
            return Response(
                {'error': 'Dataset not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            pdf_buffer = generate_pdf_report(dataset)
            
            response = HttpResponse(pdf_buffer.read(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{dataset.file_name.replace(".csv", "")}_report.pdf"'
            
            return response
            
        except Exception as e:
            return Response(
                {'error': f'Failed to generate report: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class HealthCheckView(APIView):
    """
    Health check endpoint.
    GET /api/health/
    """
    permission_classes = (AllowAny,)
    
    def get(self, request):
        return Response({'status': 'healthy'}, status=status.HTTP_200_OK)
