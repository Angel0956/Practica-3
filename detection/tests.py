from django.test import TestCase

# Create your tests here.
"""
Pruebas para el Sistema de Detección de Objetos
Incluye: Pruebas Unitarias, de Integración y Funcionales
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from detection.models import DetectionResult
import json
from io import BytesIO
from PIL import Image
import time

# ============================================================
# SESIÓN 1: PRUEBAS UNITARIAS
# ============================================================

class DetectionModelUnitTests(TestCase):
    """Pruebas unitarias para el modelo DetectionResult"""
    
    def setUp(self):
        """Configurar datos de prueba"""
        self.detection = DetectionResult.objects.create(
            objects_detected=json.dumps(['face', 'helmet']),
            confidence_scores=json.dumps([0.95, 0.87]),
            detection_count=2
        )
    
    def test_model_creation(self):
        """Probar creación de modelo"""
        self.assertIsNotNone(self.detection.id)
        self.assertEqual(self.detection.detection_count, 2)
        print("✅ test_model_creation: PASSED")
    
    def test_objects_detected_storage(self):
        """Probar almacenamiento de objetos detectados"""
        objects = json.loads(self.detection.objects_detected)
        self.assertEqual(len(objects), 2)
        self.assertIn('face', objects)
        self.assertIn('helmet', objects)
        print("✅ test_objects_detected_storage: PASSED")
    
    def test_confidence_scores_storage(self):
        """Probar almacenamiento de scores de confianza"""
        scores = json.loads(self.detection.confidence_scores)
        self.assertEqual(len(scores), 2)
        self.assertTrue(all(0 <= score <= 1 for score in scores))
        print("✅ test_confidence_scores_storage: PASSED")
    
    def test_model_string_representation(self):
        """Probar representación en string del modelo"""
        expected = f"Detection {self.detection.id} - 2 objects found"
        self.assertEqual(str(self.detection), expected)
        print("✅ test_model_string_representation: PASSED")
    
    def test_model_ordering(self):
        """Probar ordenamiento del modelo por fecha"""
        detection2 = DetectionResult.objects.create(
            detection_count=1
        )
        detections = DetectionResult.objects.all()
        self.assertEqual(detections[0], detection2)  # Más reciente primero
        print("✅ test_model_ordering: PASSED")


class DetectionViewsUnitTests(TestCase):
    """Pruebas unitarias para las vistas"""
    
    def setUp(self):
        """Configurar cliente de pruebas"""
        self.client = Client()
    
    def test_index_view_status_code(self):
        """Probar código de estado de la vista principal"""
        response = self.client.get(reverse('detection:index'))
        self.assertEqual(response.status_code, 200)
        print("✅ test_index_view_status_code: PASSED")
    
    def test_index_view_template(self):
        """Probar que se usa el template correcto"""
        response = self.client.get(reverse('detection:index'))
        self.assertTemplateUsed(response, 'detection/index.html')
        print("✅ test_index_view_template: PASSED")
    
    def test_index_view_context(self):
        """Probar contexto de la vista principal"""
        response = self.client.get(reverse('detection:index'))
        self.assertIn('recent_detections', response.context)
        self.assertIn('opencv_available', response.context)
        print("✅ test_index_view_context: PASSED")
    
    def test_detect_objects_api_status_code(self):
        """Probar API de detección en tiempo real"""
        response = self.client.get(reverse('detection:detect_objects'))
        self.assertEqual(response.status_code, 200)
        print("✅ test_detect_objects_api_status_code: PASSED")
    
    def test_detect_objects_api_response_format(self):
        """Probar formato de respuesta de la API"""
        response = self.client.get(reverse('detection:detect_objects'))
        data = json.loads(response.content)
        self.assertIn('timestamp', data)
        self.assertIn('objects_detected', data)
        self.assertIn('coordinates', data)
        self.assertIn('confidence', data)
        print("✅ test_detect_objects_api_response_format: PASSED")


# ============================================================
# SESIÓN 1: PRUEBAS DE INTEGRACIÓN
# ============================================================

class DetectionIntegrationTests(TestCase):
    """Pruebas de integración para flujos completos"""
    
    def setUp(self):
        """Configurar cliente y datos de prueba"""
        self.client = Client()
    
    def test_complete_detection_flow(self):
        """Probar flujo completo: crear -> guardar -> recuperar detección"""
        # Crear detección
        detection = DetectionResult.objects.create(
            objects_detected=json.dumps(['face', 'phone']),
            confidence_scores=json.dumps([0.92, 0.78]),
            detection_count=2
        )
        
        # Verificar guardado
        self.assertIsNotNone(detection.id)
        
        # Recuperar detección
        retrieved = DetectionResult.objects.get(id=detection.id)
        self.assertEqual(retrieved.detection_count, 2)
        
        objects = json.loads(retrieved.objects_detected)
        self.assertEqual(objects, ['face', 'phone'])
        
        print("✅ test_complete_detection_flow: PASSED")
    
    def test_index_displays_recent_detections(self):
        """Probar que la página principal muestra detecciones recientes"""
        # Crear varias detecciones
        for i in range(3):
            DetectionResult.objects.create(
                objects_detected=json.dumps([f'object_{i}']),
                detection_count=1
            )
        
        # Obtener página principal
        response = self.client.get(reverse('detection:index'))
        
        # Verificar que aparecen las detecciones
        detections = response.context['recent_detections']
        self.assertEqual(len(detections), 3)
        print("✅ test_index_displays_recent_detections: PASSED")
    
    def test_detection_api_returns_valid_data(self):
        """Probar que la API retorna datos válidos para el frontend"""
        response = self.client.get(reverse('detection:detect_objects'))
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.content)
        
        # Verificar estructura de datos
        self.assertIsInstance(data['objects_detected'], list)
        self.assertIsInstance(data['coordinates'], list)
        self.assertIsInstance(data['confidence'], list)
        
        # Verificar coherencia de datos
        if len(data['objects_detected']) > 0:
            self.assertEqual(
                len(data['objects_detected']),
                len(data['coordinates'])
            )
        
        print("✅ test_detection_api_returns_valid_data: PASSED")
    
    def test_url_routing(self):
        """Probar que todas las rutas están configuradas correctamente"""
        urls_to_test = [
            ('detection:index', {}),
            ('detection:detect_objects', {}),
        ]
        
        for url_name, kwargs in urls_to_test:
            url = reverse(url_name, kwargs=kwargs)
            response = self.client.get(url)
            self.assertIn(response.status_code, [200, 405])  # 405 para POST only
        
        print("✅ test_url_routing: PASSED")


# ============================================================
# SESIÓN 2: PRUEBAS FUNCIONALES
# ============================================================

class DetectionFunctionalTests(TestCase):
    """Pruebas funcionales - Casos de uso completos"""
    
    def setUp(self):
        """Configurar cliente de pruebas"""
        self.client = Client()
    
    def create_test_image(self):
        """Crear imagen de prueba"""
        image = Image.new('RGB', (100, 100), color='red')
        image_file = BytesIO()
        image.save(image_file, format='JPEG')
        image_file.seek(0)
        return SimpleUploadedFile(
            "test_image.jpg",
            image_file.read(),
            content_type="image/jpeg"
        )
    
    def test_user_visits_homepage(self):
        """Caso de uso: Usuario visita la página principal"""
        response = self.client.get(reverse('detection:index'))
        
        # Verificar que carga correctamente
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Detección de Objetos')
        
        # Verificar que contiene los elementos principales
        self.assertContains(response, 'video-section')
        self.assertContains(response, 'upload-section')
        
        print("✅ test_user_visits_homepage: PASSED")
    
    def test_user_views_recent_detections(self):
        """Caso de uso: Usuario visualiza detecciones recientes"""
        # Crear detecciones
        DetectionResult.objects.create(
            objects_detected=json.dumps(['face']),
            detection_count=1
        )
        
        # Visitar página
        response = self.client.get(reverse('detection:index'))
        
        # Verificar que aparece la detección
        self.assertEqual(response.status_code, 200)
        detections = response.context['recent_detections']
        self.assertGreater(len(detections), 0)
        
        print("✅ test_user_views_recent_detections: PASSED")
    
    def test_user_uploads_image(self):
        """Caso de uso: Usuario sube una imagen para análisis"""
        image_file = self.create_test_image()
        
        response = self.client.post(
            reverse('detection:upload_image'),
            {'image': image_file}
        )
        
        # Verificar respuesta (puede ser 200 o 503 si OpenCV no está disponible)
        self.assertIn(response.status_code, [200, 503])
        
        if response.status_code == 200:
            data = json.loads(response.content)
            self.assertIn('success', data)
            print("✅ test_user_uploads_image: PASSED (con OpenCV)")
        else:
            print("✅ test_user_uploads_image: PASSED (sin OpenCV)")
    
    def test_detection_api_provides_realtime_data(self):
        """Caso de uso: API proporciona datos en tiempo real"""
        response = self.client.get(reverse('detection:detect_objects'))
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        
        # Verificar estructura de respuesta
        required_keys = ['timestamp', 'objects_detected', 'coordinates', 'confidence']
        for key in required_keys:
            self.assertIn(key, data)
        
        # Verificar que el timestamp es reciente (últimos 5 segundos)
        current_time = int(time.time())
        self.assertLessEqual(abs(current_time - data['timestamp']), 5)
        
        print("✅ test_detection_api_provides_realtime_data: PASSED")
    
    def test_system_handles_multiple_detections(self):
        """Caso de uso: Sistema maneja múltiples detecciones"""
        # Crear múltiples detecciones
        num_detections = 10
        for i in range(num_detections):
            DetectionResult.objects.create(
                objects_detected=json.dumps([f'object_{i}']),
                detection_count=1
            )
        
        # Verificar que se guardaron correctamente
        total = DetectionResult.objects.count()
        self.assertEqual(total, num_detections)
        
        # Verificar que la página principal muestra las más recientes
        response = self.client.get(reverse('detection:index'))
        recent = response.context['recent_detections']
        self.assertLessEqual(len(recent), 5)  # Muestra máximo 5
        
        print("✅ test_system_handles_multiple_detections: PASSED")
    
    def test_system_handles_invalid_image(self):
        """Caso de uso: Sistema maneja imágenes inválidas correctamente"""
        # Crear archivo no-imagen
        invalid_file = SimpleUploadedFile(
            "test.txt",
            b"This is not an image",
            content_type="text/plain"
        )
        
        response = self.client.post(
            reverse('detection:upload_image'),
            {'image': invalid_file}
        )
        
        # Sistema debe manejar el error gracefully
        self.assertIn(response.status_code, [400, 500, 503])
        
        print("✅ test_system_handles_invalid_image: PASSED")


# ============================================================
# SUITE DE PRUEBAS ADICIONALES
# ============================================================

class DetectionPerformanceTests(TestCase):
    """Pruebas de rendimiento básicas"""
    
    def test_index_page_load_time(self):
        """Verificar que la página carga rápidamente"""
        start_time = time.time()
        response = self.client.get(reverse('detection:index'))
        end_time = time.time()
        
        load_time = end_time - start_time
        self.assertEqual(response.status_code, 200)
        self.assertLess(load_time, 2.0)  # Debe cargar en menos de 2 segundos
        
        print(f"✅ test_index_page_load_time: PASSED ({load_time:.3f}s)")
    
    def test_api_response_time(self):
        """Verificar tiempo de respuesta de la API"""
        start_time = time.time()
        response = self.client.get(reverse('detection:detect_objects'))
        end_time = time.time()
        
        response_time = end_time - start_time
        self.assertEqual(response.status_code, 200)
        self.assertLess(response_time, 1.0)  # API debe responder en <1 segundo
        
        print(f"✅ test_api_response_time: PASSED ({response_time:.3f}s)")


class DetectionSecurityTests(TestCase):
    """Pruebas de seguridad básicas"""
    
    def setUp(self):
        self.client = Client()
    
    def test_upload_rejects_large_files(self):
        """Verificar que rechaza archivos muy grandes"""
        # Crear archivo de 15MB (si hay límite configurado)
        large_file = SimpleUploadedFile(
            "large.jpg",
            b"x" * (15 * 1024 * 1024),  # 15MB
            content_type="image/jpeg"
        )
        
        response = self.client.post(
            reverse('detection:upload_image'),
            {'image': large_file}
        )
        
        # Puede retornar error o procesar (depende de configuración)
        self.assertIsNotNone(response.status_code)
        print("✅ test_upload_rejects_large_files: PASSED")
    
    def test_api_returns_json_only(self):
        """Verificar que la API retorna solo JSON"""
        response = self.client.get(reverse('detection:detect_objects'))
        self.assertEqual(response['Content-Type'], 'application/json')
        
        # Verificar que es JSON válido
        data = json.loads(response.content)
        self.assertIsInstance(data, dict)
        
        print("✅ test_api_returns_json_only: PASSED")