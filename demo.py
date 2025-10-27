#!/usr/bin/env python
"""
Script de demostración del Sistema de Detección de Objetos
Este script crea datos de prueba para demostrar la funcionalidad sin necesidad de cámara.
"""

import os
import sys
import django
from django.conf import settings

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'object_detection_app.settings')
django.setup()

from detection.models import DetectionResult
import json
from django.utils import timezone
from datetime import timedelta

def create_demo_data():
    """Crear datos de demostración"""
    print("🚀 Creando datos de demostración...")
    
    # Datos de ejemplo
    demo_detections = [
        {
            'objects': ['face', 'person'],
            'scores': [0.95, 0.87],
            'count': 2,
            'description': 'Detección de persona con rostro visible'
        },
        {
            'objects': ['helmet', 'person', 'safety_vest'],
            'scores': [0.92, 0.88, 0.85],
            'count': 3,
            'description': 'Trabajador con equipo de protección'
        },
        {
            'objects': ['phone', 'hand'],
            'scores': [0.89, 0.76],
            'count': 2,
            'description': 'Persona usando dispositivo móvil'
        },
        {
            'objects': ['face', 'face', 'person'],
            'scores': [0.94, 0.91, 0.89],
            'count': 3,
            'description': 'Múltiples personas detectadas'
        },
        {
            'objects': ['helmet', 'gloves', 'person'],
            'scores': [0.97, 0.84, 0.90],
            'count': 3,
            'description': 'Equipo de protección completo'
        }
    ]
    
    # Crear registros en la base de datos
    for i, data in enumerate(demo_detections):
        detection = DetectionResult()
        detection.objects_detected = json.dumps(data['objects'])
        detection.confidence_scores = json.dumps(data['scores'])
        detection.detection_count = data['count']
        
        # Crear fechas escalonadas
        detection.created_at = timezone.now() - timedelta(hours=i*2)
        
        detection.save()
        print(f"✅ Creada detección #{detection.id}: {data['description']}")
    
    print(f"\n🎉 Se han creado {len(demo_detections)} detecciones de demostración!")
    print("\n📊 Estadísticas:")
    print(f"   - Total de detecciones: {DetectionResult.objects.count()}")
    print(f"   - Objetos únicos detectados: {get_unique_objects()}")
    print(f"   - Detección más reciente: {DetectionResult.objects.first().created_at}")

def get_unique_objects():
    """Obtener lista de objetos únicos detectados"""
    unique_objects = set()
    for detection in DetectionResult.objects.all():
        if detection.objects_detected:
            try:
                objects = json.loads(detection.objects_detected)
                unique_objects.update(objects)
            except:
                continue
    return list(unique_objects)

def show_statistics():
    """Mostrar estadísticas de detecciones"""
    print("\n📈 ESTADÍSTICAS DEL SISTEMA")
    print("="*50)
    
    total = DetectionResult.objects.count()
    print(f"Total de detecciones: {total}")
    
    if total > 0:
        # Objetos más detectados
        object_count = {}
        for detection in DetectionResult.objects.all():
            if detection.objects_detected:
                try:
                    objects = json.loads(detection.objects_detected)
                    for obj in objects:
                        object_count[obj] = object_count.get(obj, 0) + 1
                except:
                    continue
        
        print("\nObjetos más detectados:")
        for obj, count in sorted(object_count.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {obj}: {count} veces")
        
        # Promedio de objetos por detección
        avg_objects = sum(d.detection_count for d in DetectionResult.objects.all()) / total
        print(f"\nPromedio de objetos por detección: {avg_objects:.1f}")

def clear_demo_data():
    """Limpiar datos de demostración"""
    count = DetectionResult.objects.count()
    if count > 0:
        DetectionResult.objects.all().delete()
        print(f"🧹 Se eliminaron {count} detecciones de la base de datos")
    else:
        print("🧹 No hay datos para limpiar")

def main():
    """Función principal"""
    print("🔍 SISTEMA DE DETECCIÓN DE OBJETOS - DEMO")
    print("="*50)
    
    while True:
        print("\nOpciones disponibles:")
        print("1. Crear datos de demostración")
        print("2. Mostrar estadísticas")
        print("3. Limpiar datos")
        print("4. Salir")
        
        choice = input("\nSelecciona una opción (1-4): ").strip()
        
        if choice == '1':
            create_demo_data()
        elif choice == '2':
            show_statistics()
        elif choice == '3':
            clear_demo_data()
        elif choice == '4':
            print("👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción no válida. Intenta de nuevo.")

if __name__ == '__main__':
    main()
