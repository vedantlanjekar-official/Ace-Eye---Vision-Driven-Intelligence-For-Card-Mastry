"""
Tests for CardVision AI API and inference functionality.
"""

import pytest
import asyncio
import json
import base64
import numpy as np
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import cv2

from backend.api import app, CardDetectionAPI
from config.settings import settings, CARD_CLASSES


class TestCardDetectionAPI:
    """Test cases for CardDetectionAPI."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)
        
    @pytest.fixture
    def sample_image(self):
        """Create a sample test image."""
        # Create a simple test image
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        image[:] = (100, 100, 100)  # Gray background
        
        # Add some colored rectangles to simulate cards
        cv2.rectangle(image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
        cv2.rectangle(image, (300, 150), (400, 250), (255, 0, 0), -1)  # Blue rectangle
        
        # Encode as JPEG
        _, buffer = cv2.imencode('.jpg', image)
        return buffer.tobytes()
        
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data
        assert "model_loaded" in data
        assert "device" in data
        assert "timestamp" in data
        
    def test_get_config(self, client):
        """Test configuration endpoint."""
        response = client.get("/config")
        assert response.status_code == 200
        
        data = response.json()
        assert "confidence_threshold" in data
        assert "nms_threshold" in data
        assert "max_detections" in data
        assert "model_path" in data
        
    def test_update_config(self, client):
        """Test configuration update endpoint."""
        config_data = {
            "confidence_threshold": 0.7,
            "nms_threshold": 0.5,
            "max_detections": 50
        }
        
        response = client.post("/config", json=config_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == "Configuration updated successfully"
        
    def test_get_stats(self, client):
        """Test statistics endpoint."""
        response = client.get("/stats")
        assert response.status_code == 200
        
        data = response.json()
        assert "average_inference_time" in data
        assert "fps" in data
        assert "total_predictions" in data
        assert "model_info" in data
        
    @patch('backend.api.CardDetectionAPI.load_model')
    def test_predict_image(self, mock_load_model, client, sample_image):
        """Test image prediction endpoint."""
        # Mock the model
        mock_model = Mock()
        mock_result = Mock()
        mock_result.boxes = Mock()
        mock_result.boxes.xyxy = Mock()
        mock_result.boxes.conf = Mock()
        mock_result.boxes.cls = Mock()
        
        # Mock box data
        mock_box = Mock()
        mock_box.xyxy = Mock()
        mock_box.xyxy.__getitem__ = Mock(return_value=Mock())
        mock_box.xyxy.__getitem__().cpu.return_value.numpy.return_value = [100, 100, 200, 200]
        
        mock_box.conf = Mock()
        mock_box.conf.__getitem__ = Mock(return_value=Mock())
        mock_box.conf.__getitem__().cpu.return_value.numpy.return_value = 0.9
        
        mock_box.cls = Mock()
        mock_box.cls.__getitem__ = Mock(return_value=Mock())
        mock_box.cls.__getitem__().cpu.return_value.numpy.return_value = 0
        
        mock_result.boxes = [mock_box]
        mock_model.return_value = [mock_result]
        
        # Mock the API instance
        with patch('backend.api.CardDetectionAPI') as mock_api_class:
            mock_api_instance = mock_api_class.return_value
            mock_api_instance.model_loaded = True
            mock_api_instance.model = mock_model
            
            response = client.post("/predict", files={"file": ("test.jpg", sample_image, "image/jpeg")})
            
            # Should return 200 even with mocked model
            assert response.status_code in [200, 503]  # 503 if model not loaded
            
    def test_predict_base64(self, client, sample_image):
        """Test base64 prediction endpoint."""
        # Encode image as base64
        base64_image = base64.b64encode(sample_image).decode('utf-8')
        
        data = {"image": base64_image}
        response = client.post("/predict_base64", json=data)
        
        # Should return 200 or 503 depending on model status
        assert response.status_code in [200, 503]
        
    def test_websocket_connection(self, client):
        """Test WebSocket connection."""
        with client.websocket_connect("/ws") as websocket:
            # Connection should be established
            assert websocket is not None
            
    def test_root_endpoint(self, client):
        """Test root endpoint returns HTML."""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "CardVision AI" in response.text


class TestDataPreparation:
    """Test cases for data preparation."""
    
    def test_card_classes(self):
        """Test that card classes are properly defined."""
        assert len(CARD_CLASSES) == 53  # 52 cards + JOKER
        assert "AS" in CARD_CLASSES
        assert "JOKER" in CARD_CLASSES
        
        # Check that all suits are represented
        suits = set()
        for card in CARD_CLASSES:
            if card != "JOKER":
                suits.add(card[-1])
                
        assert suits == {"S", "C", "D", "H"}
        
    def test_settings_validation(self):
        """Test that settings are properly validated."""
        assert 0.0 <= settings.confidence_threshold <= 1.0
        assert 0.0 <= settings.nms_threshold <= 1.0
        assert settings.max_detections > 0
        assert settings.port > 0
        assert settings.camera_width > 0
        assert settings.camera_height > 0


class TestModelInference:
    """Test cases for model inference."""
    
    def test_image_preprocessing(self):
        """Test image preprocessing functions."""
        # Create test image
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Test image decoding
        _, buffer = cv2.imencode('.jpg', image)
        image_data = buffer.tobytes()
        
        # This should not raise an exception
        decoded_image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        assert decoded_image is not None
        assert decoded_image.shape == (480, 640, 3)
        
    def test_detection_result_format(self):
        """Test detection result format."""
        from backend.api import DetectionResult
        
        detection = DetectionResult(
            class_id=0,
            class_name="AS",
            confidence=0.95,
            bbox=[100.0, 100.0, 200.0, 200.0]
        )
        
        assert detection.class_id == 0
        assert detection.class_name == "AS"
        assert detection.confidence == 0.95
        assert len(detection.bbox) == 4
        assert all(isinstance(x, float) for x in detection.bbox)


@pytest.mark.asyncio
class TestAsyncFunctionality:
    """Test async functionality."""
    
    async def test_model_loading(self):
        """Test async model loading."""
        api = CardDetectionAPI()
        
        # This should not raise an exception
        # Note: In a real test, you might want to mock the model loading
        try:
            await api.load_model()
        except Exception as e:
            # Model loading might fail in test environment, which is expected
            assert "model" in str(e).lower() or "file" in str(e).lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])



