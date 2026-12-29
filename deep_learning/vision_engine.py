"""
Vision Engine - Computer vision and image processing using deep learning models
"""

import logging
from typing import Dict, Any, List, Optional
import asyncio
import numpy as np
import cv2
from PIL import Image
import torch
from datetime import datetime

# Deep learning models
try:
    from transformers import (
        AutoImageProcessor, 
        AutoModelForObjectDetection,
        AutoModelForImageClassification,
        AutoModelForDepthEstimation
    )
    TRANSFORMERS_AVAILABLE = True
except (ImportError, AttributeError, RuntimeError) as exc:
    logging.warning("Vision model import failed: %s", exc)
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available, using fallback implementations")

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except (ImportError, AttributeError, RuntimeError) as exc:
    logging.warning("OCR model import failed: %s", exc)
    EASYOCR_AVAILABLE = False
    logging.warning("EasyOCR not available, using fallback implementations")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logging.warning("MediaPipe not available, using fallback implementations")

logger = logging.getLogger(__name__)

class VisionEngine:
    """
    Computer vision engine using deep learning models for:
    - Object detection
    - Image classification
    - OCR (text extraction)
    - Face detection
    - Hand tracking for gestures
    - Depth estimation
    """
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.is_active = False
        
        # Models
        self.object_detector = None
        self.image_classifier = None
        self.ocr_reader = None
        self.face_detector = None
        self.hand_tracker = None
        self.depth_estimator = None
        
        # Image processors
        self.image_processor = None
        
        # Initialize models
        self._initialize_models()
        
        logger.info("Vision Engine initialized")
    
    def _initialize_models(self):
        """Initialize deep learning models"""
        logger.info("Initializing vision models...")
        
        # Initialize object detection
        if TRANSFORMERS_AVAILABLE:
            try:
                logger.info("Loading object detection model...")
                self.image_processor = AutoImageProcessor.from_pretrained("facebook/detr-resnet-50")
                self.object_detector = AutoModelForObjectDetection.from_pretrained("facebook/detr-resnet-50")
                self.object_detector.to(self.device)
                logger.info("Object detection model loaded")
            except Exception as e:
                logger.error(f"Failed to load object detection model: {e}")
        
        # Initialize OCR
        if EASYOCR_AVAILABLE:
            try:
                logger.info("Loading OCR model...")
                self.ocr_reader = easyocr.Reader(['en'], gpu=self.device == 'cuda')
                logger.info("OCR model loaded")
            except Exception as e:
                logger.error(f"Failed to load OCR model: {e}")
        
        # Initialize MediaPipe for face and hand detection
        if MEDIAPIPE_AVAILABLE:
            try:
                logger.info("Loading MediaPipe models...")
                mp_face_detection = mp.solutions.face_detection
                mp_hands = mp.solutions.hands
                
                self.face_detector = mp_face_detection.FaceDetection(
                    model_selection=0, min_detection_confidence=0.5
                )
                self.hand_tracker = mp_hands.Hands(
                    static_image_mode=False,
                    max_num_hands=2,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                logger.info("MediaPipe models loaded")
            except Exception as e:
                logger.error(f"Failed to load MediaPipe models: {e}")
        
        # Initialize image classifier
        if TRANSFORMERS_AVAILABLE:
            try:
                logger.info("Loading image classification model...")
                self.image_classifier = AutoModelForImageClassification.from_pretrained(
                    "google/vit-base-patch16-224"
                )
                self.image_classifier.to(self.device)
                logger.info("Image classification model loaded")
            except Exception as e:
                logger.error(f"Failed to load image classification model: {e}")
    
    async def process_image(self, image_data: bytes) -> Dict[str, Any]:
        """
        Process an image and extract comprehensive information
        """
        logger.info("Processing image")
        
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data))
            image_np = np.array(image)
            
            # Run all vision tasks
            results = await asyncio.gather(
                self.detect_objects(image_np),
                self.extract_text(image_data),
                self.analyze_scene(image_np),
                self.detect_faces(image_np),
                return_exceptions=True
            )
            
            return {
                "objects_detected": results[0] if not isinstance(results[0], Exception) else [],
                "text_extracted": results[1] if not isinstance(results[1], Exception) else "",
                "scene_analysis": results[2] if not isinstance(results[2], Exception) else {},
                "faces_detected": results[3] if not isinstance(results[3], Exception) else [],
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def detect_objects(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect objects in an image using DETR
        """
        if not self.object_detector or not self.image_processor:
            return []
        
        try:
            # Convert PIL Image to RGB
            if image.shape[2] == 4:  # RGBA
                image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            elif image.shape[2] == 3:  # BGR (OpenCV default)
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            pil_image = Image.fromarray(image)
            
            # Process image
            inputs = self.image_processor(images=pil_image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Detect objects
            with torch.no_grad():
                outputs = self.object_detector(**inputs)
            
            # Process results
            target_sizes = torch.tensor([pil_image.size[::-1]])
            results = self.image_processor.post_process_object_detection(
                outputs, target_sizes=target_sizes, threshold=0.9
            )[0]
            
            # Format results
            objects = []
            for score, label, box in zip(results["scores"], results["labels"], results["boxes"]):
                box = box.tolist()
                objects.append({
                    "label": self.object_detector.config.id2label[label.item()],
                    "confidence": score.item(),
                    "bbox": {
                        "x_min": box[0],
                        "y_min": box[1],
                        "x_max": box[2],
                        "y_max": box[3]
                    }
                })
            
            return objects
            
        except Exception as e:
            logger.error(f"Object detection error: {e}")
            return []
    
    async def extract_text(self, image_data: bytes) -> str:
        """
        Extract text from an image using EasyOCR
        """
        if not self.ocr_reader:
            return ""
        
        try:
            # Read image
            image = Image.open(io.BytesIO(image_data))
            image_np = np.array(image)
            
            # Extract text
            results = self.ocr_reader.readtext(image_np)
            
            # Combine all detected text
            text_parts = [result[1] for result in results]
            return " ".join(text_parts)
            
        except Exception as e:
            logger.error(f"OCR error: {e}")
            return ""
    
    async def analyze_scene(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze the overall scene using image classification
        """
        if not self.image_classifier:
            return self._basic_scene_analysis(image)
        
        try:
            # Convert to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            pil_image = Image.fromarray(image)
            
            # Classify image
            inputs = self.image_processor(images=pil_image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.image_classifier(**inputs)
            
            # Get top predictions
            logits = outputs.logits
            top_predictions = torch.topk(logits, k=5)
            
            predictions = []
            for score, label_id in zip(top_predictions.values[0], top_predictions.indices[0]):
                label = self.image_classifier.config.id2label[label_id.item()]
                predictions.append({
                    "label": label,
                    "confidence": score.item()
                })
            
            return {
                "scene_type": predictions[0]["label"] if predictions else "unknown",
                "confidence": predictions[0]["confidence"] if predictions else 0.0,
                "top_predictions": predictions,
                "lighting": self._estimate_lighting(image),
                "composition": self._analyze_composition(image)
            }
            
        except Exception as e:
            logger.error(f"Scene analysis error: {e}")
            return self._basic_scene_analysis(image)
    
    def _basic_scene_analysis(self, image: np.ndarray) -> Dict[str, Any]:
        """Basic scene analysis without deep learning"""
        return {
            "scene_type": "unknown",
            "lighting": self._estimate_lighting(image),
            "composition": self._analyze_composition(image),
            "dominant_colors": self._get_dominant_colors(image)
        }
    
    def _estimate_lighting(self, image: np.ndarray) -> str:
        """Estimate lighting conditions"""
        if len(image.shape) < 2:
            return "unknown"
        
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if len(image.shape) == 3 else image
        brightness = np.mean(gray)
        
        if brightness < 50:
            return "dark"
        elif brightness < 150:
            return "normal"
        else:
            return "bright"
    
    def _analyze_composition(self, image: np.ndarray) -> str:
        """Analyze image composition"""
        height, width = image.shape[:2]
        
        # Simple center-weighted analysis
        center_region = image[height//4:3*height//4, width//4:3*width//4]
        edge_region = np.concatenate([
            image[:height//4, :],
            image[3*height//4:, :],
            image[:, :width//4],
            image[:, 3*width//4:]
        ])
        
        center_brightness = np.mean(center_region) if len(center_region.shape) > 0 else 0
        edge_brightness = np.mean(edge_region) if len(edge_region.shape) > 0 else 0
        
        if center_brightness > edge_brightness * 1.2:
            return "centered"
        elif center_brightness < edge_brightness * 0.8:
            return "edge_weighted"
        else:
            return "balanced"
    
    def _get_dominant_colors(self, image: np.ndarray, k: int = 3) -> List[str]:
        """Get dominant colors using k-means clustering"""
        try:
            from sklearn.cluster import KMeans
            
            # Reshape image
            pixels = image.reshape(-1, 3)
            
            # Apply k-means
            kmeans = KMeans(n_clusters=k, random_state=42)
            kmeans.fit(pixels)
            
            # Get colors
            colors = kmeans.cluster_centers_.astype(int)
            return [f"rgb({color[0]}, {color[1]}, {color[2]})" for color in colors]
            
        except ImportError:
            # Fallback to simple average
            if len(image.shape) == 3:
                avg_color = np.mean(image, axis=(0, 1)).astype(int)
                return [f"rgb({avg_color[0]}, {avg_color[1]}, {avg_color[2]})"]
            return []
    
    async def detect_faces(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect faces in an image using MediaPipe
        """
        if not self.face_detector:
            return []
        
        try:
            # Convert to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image
            
            # Detect faces
            results = self.face_detector.process(image_rgb)
            
            faces = []
            if results.detections:
                for detection in results.detections:
                    bbox = detection.location_data.relative_bounding_box
                    h, w = image.shape[:2]
                    
                    faces.append({
                        "bbox": {
                            "x_min": int(bbox.xmin * w),
                            "y_min": int(bbox.ymin * h),
                            "x_max": int((bbox.xmin + bbox.width) * w),
                            "y_max": int((bbox.ymin + bbox.height) * h)
                        },
                        "confidence": detection.score[0]
                    })
            
            return faces
            
        except Exception as e:
            logger.error(f"Face detection error: {e}")
            return []
    
    async def track_hands(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Track hands and detect gestures using MediaPipe
        """
        if not self.hand_tracker:
            return []
        
        try:
            # Convert to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image
            
            # Track hands
            results = self.hand_tracker.process(image_rgb)
            
            hands = []
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Extract landmark positions
                    landmarks = []
                    for landmark in hand_landmarks.landmark:
                        landmarks.append({
                            "x": landmark.x,
                            "y": landmark.y,
                            "z": landmark.z
                        })
                    
                    # Detect simple gesture
                    gesture = self._detect_gesture(landmarks)
                    
                    hands.append({
                        "landmarks": landmarks,
                        "gesture": gesture
                    })
            
            return hands
            
        except Exception as e:
            logger.error(f"Hand tracking error: {e}")
            return []
    
    def _detect_gesture(self, landmarks: List[Dict[str, float]]) -> str:
        """Detect simple hand gestures from landmarks"""
        # Simple gesture detection based on finger positions
        # Landmarks: 0=wrist, 4=thumb_tip, 8=index tip, 12=middle tip, 16=ring tip, 20=pinky tip
        
        if len(landmarks) < 21:
            return "unknown"
        
        # Check if fingers are extended
        thumb_extended = landmarks[4]["y"] < landmarks[3]["y"]
        index_extended = landmarks[8]["y"] < landmarks[6]["y"]
        middle_extended = landmarks[12]["y"] < landmarks[10]["y"]
        ring_extended = landmarks[16]["y"] < landmarks[14]["y"]
        pinky_extended = landmarks[20]["y"] < landmarks[18]["y"]
        
        # Detect common gestures
        if index_extended and middle_extended and not ring_extended and not pinky_extended:
            return "peace"
        elif all([thumb_extended, index_extended, middle_extended, ring_extended, pinky_extended]):
            return "open_palm"
        elif not any([index_extended, middle_extended, ring_extended, pinky_extended]):
            return "fist"
        elif index_extended and not any([middle_extended, ring_extended, pinky_extended]):
            return "point"
        else:
            return "unknown"
    
    async def compare_images(self, image1: bytes, image2: bytes) -> float:
        """
        Compare two images and return similarity score
        """
        try:
            # Load images
            img1 = Image.open(io.BytesIO(image1))
            img2 = Image.open(io.BytesIO(image2))
            
            # Resize to same size
            img1 = img1.resize((224, 224))
            img2 = img2.resize((224, 224))
            
            # Convert to arrays
            arr1 = np.array(img1)
            arr2 = np.array(img2)
            
            # Calculate structural similarity
            if arr1.shape == arr2.shape:
                # Simple correlation
                correlation = np.corrcoef(arr1.ravel(), arr2.ravel())[0, 1]
                return max(0, correlation)  # Ensure non-negative
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Image comparison error: {e}")
            return 0.0
    
    async def start_video_stream(self):
        """
        Start processing video stream
        """
        self.is_active = True
        logger.info("Started video stream processing")
    
    async def stop_video_stream(self):
        """
        Stop processing video stream
        """
        self.is_active = False
        logger.info("Stopped video stream processing")
    
    async def process_video_frame(self, frame_data: bytes) -> Dict[str, Any]:
        """
        Process a single video frame
        """
        if not self.is_active:
            return {"status": "inactive"}
        
        return await self.process_image(frame_data)
    
    async def get_camera_info(self) -> Dict[str, Any]:
        """
        Get information about available cameras
        """
        try:
            # Try to open cameras
            available_cameras = 0
            for i in range(4):  # Check first 4 cameras
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    available_cameras += 1
                    cap.release()
            
            return {
                "available_cameras": available_cameras,
                "active_camera": 0 if available_cameras > 0 else None,
                "resolution": "1920x1080",
                "fps": 30,
                "device": self.device
            }
            
        except Exception as e:
            logger.error(f"Error getting camera info: {e}")
            return {
                "available_cameras": 0,
                "error": str(e)
            }
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the vision engine
        """
        return {
            "object_detection_available": self.object_detector is not None,
            "ocr_available": self.ocr_reader is not None,
            "face_detection_available": self.face_detector is not None,
            "hand_tracking_available": self.hand_tracker is not None,
            "image_classification_available": self.image_classifier is not None,
            "device": self.device,
            "transformers_available": TRANSFORMERS_AVAILABLE,
            "easyocr_available": EASYOCR_AVAILABLE,
            "mediapipe_available": MEDIAPIPE_AVAILABLE,
            "timestamp": datetime.now().isoformat()
        }

# Import io for bytes handling  
import io
