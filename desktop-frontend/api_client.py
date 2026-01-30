"""
API Client for Desktop Application
Handles all communication with the Django backend.
"""
import requests
from typing import Optional, Dict, Any, Tuple
import json


class APIClient:
    """API Client for communicating with the Django backend."""
    
    def __init__(self, base_url: str = "http://localhost:8000/api"):
        self.base_url = base_url
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self.username: Optional[str] = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers with authentication token."""
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers
    
    def _handle_response(self, response: requests.Response) -> Tuple[bool, Any]:
        """Handle API response and return (success, data/error)."""
        try:
            data = response.json()
        except json.JSONDecodeError:
            data = response.text or response.content
        
        if response.status_code >= 200 and response.status_code < 300:
            return True, data
        else:
            error_msg = data.get('detail', str(data)) if isinstance(data, dict) else str(data)
            return False, error_msg
    
    def _refresh_access_token(self) -> bool:
        """Attempt to refresh the access token."""
        if not self.refresh_token:
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/auth/refresh/",
                json={"refresh": self.refresh_token}
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access")
                return True
        except Exception:
            pass
        return False
    
    def health_check(self) -> Tuple[bool, str]:
        """Check if the backend is running."""
        try:
            response = requests.get(f"{self.base_url}/health/", timeout=5)
            return response.status_code == 200, "Backend is running"
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to backend. Make sure the Django server is running."
        except Exception as e:
            return False, str(e)
    
    def login(self, username: str, password: str) -> Tuple[bool, str]:
        """Authenticate user and store tokens."""
        try:
            response = requests.post(
                f"{self.base_url}/auth/login/",
                json={"username": username, "password": password}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access")
                self.refresh_token = data.get("refresh")
                self.username = username
                return True, "Login successful"
            else:
                return False, "Invalid username or password"
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)
    
    def register(self, username: str, email: str, password: str) -> Tuple[bool, str]:
        """Register a new user."""
        try:
            response = requests.post(
                f"{self.base_url}/auth/register/",
                json={"username": username, "email": email, "password": password}
            )
            
            if response.status_code == 201:
                return True, "Registration successful"
            else:
                data = response.json()
                error_msg = data.get('username', data.get('email', data.get('password', ['Registration failed'])))[0]
                return False, error_msg
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)
    
    def logout(self):
        """Clear authentication tokens."""
        self.access_token = None
        self.refresh_token = None
        self.username = None
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated."""
        return self.access_token is not None
    
    def upload_csv(self, file_path: str) -> Tuple[bool, Any]:
        """Upload a CSV file to the backend."""
        if not self.access_token:
            return False, "Not authenticated"
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                headers = {"Authorization": f"Bearer {self.access_token}"}
                response = requests.post(
                    f"{self.base_url}/upload/",
                    files=files,
                    headers=headers
                )
            
            if response.status_code == 401:
                # Try to refresh token
                if self._refresh_access_token():
                    return self.upload_csv(file_path)
                return False, "Session expired. Please login again."
            
            return self._handle_response(response)
        except FileNotFoundError:
            return False, "File not found"
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)
    
    def get_history(self) -> Tuple[bool, Any]:
        """Get upload history."""
        if not self.access_token:
            return False, "Not authenticated"
        
        try:
            response = requests.get(
                f"{self.base_url}/history/",
                headers=self._get_headers()
            )
            
            if response.status_code == 401:
                if self._refresh_access_token():
                    return self.get_history()
                return False, "Session expired. Please login again."
            
            return self._handle_response(response)
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)
    
    def get_dataset(self, dataset_id: int) -> Tuple[bool, Any]:
        """Get a specific dataset by ID."""
        if not self.access_token:
            return False, "Not authenticated"
        
        try:
            response = requests.get(
                f"{self.base_url}/datasets/{dataset_id}/",
                headers=self._get_headers()
            )
            
            if response.status_code == 401:
                if self._refresh_access_token():
                    return self.get_dataset(dataset_id)
                return False, "Session expired. Please login again."
            
            return self._handle_response(response)
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)
    
    def download_report(self, dataset_id: int, save_path: str) -> Tuple[bool, str]:
        """Download PDF report for a dataset."""
        if not self.access_token:
            return False, "Not authenticated"
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(
                f"{self.base_url}/report/{dataset_id}/",
                headers=headers
            )
            
            if response.status_code == 401:
                if self._refresh_access_token():
                    return self.download_report(dataset_id, save_path)
                return False, "Session expired. Please login again."
            
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                return True, f"Report saved to {save_path}"
            else:
                return False, "Failed to download report"
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)
    
    def delete_dataset(self, dataset_id: int) -> Tuple[bool, str]:
        """Delete a dataset."""
        if not self.access_token:
            return False, "Not authenticated"
        
        try:
            response = requests.delete(
                f"{self.base_url}/datasets/{dataset_id}/delete/",
                headers=self._get_headers()
            )
            
            if response.status_code == 401:
                if self._refresh_access_token():
                    return self.delete_dataset(dataset_id)
                return False, "Session expired. Please login again."
            
            if response.status_code == 204:
                return True, "Dataset deleted successfully"
            else:
                return False, "Failed to delete dataset"
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to server"
        except Exception as e:
            return False, str(e)


# Global API client instance
api_client = APIClient()
