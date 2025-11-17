#!/usr/bin/env python
"""
Script para ejecutar todas las pruebas y generar reportes
"""

import os
import sys
import django
from datetime import datetime
import json

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'object_detection_app.settings')
django.setup()

from django.test.runner import DiscoverRunner
from django.test.utils import get_runner
from django.conf import settings

def generate_test_report():
    """Generar reporte de pruebas"""
    print("="*70)
    print("🧪 SISTEMA DE DETECCIÓN DE OBJETOS - EJECUCIÓN DE PRUEBAS")
    print("="*70)
    print(f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("="*70)
    print()
    
    # Configurar runner de pruebas
    TestRunner = get_runner(settings)
    test_runner = TestRunner(verbosity=2, interactive=False, keepdb=False)
    
    # Ejecutar pruebas
    print("🚀 Iniciando ejecución de pruebas...\n")
    
    failures = test_runner.run_tests(["detection.tests"])
    
    print("\n" + "="*70)
    print("📊 RESUMEN DE EJECUCIÓN")
    print("="*70)
    
    if failures == 0:
        print("✅ TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
        print("\n🎉 El sistema cumple con todos los requisitos de calidad")
    else:
        print(f"❌ SE ENCONTRARON {failures} FALLAS")
        print("\n⚠️  Revisa los detalles anteriores para más información")
    
    print("="*70)
    
    # Guardar reporte en archivo
    save_test_report(failures)
    
    return failures

def save_test_report(failures):
    """Guardar reporte de pruebas en archivo"""
    report = {
        "fecha": datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
        "resultado": "EXITOSO" if failures == 0 else "FALLIDO",
        "fallas": failures,
        "tipos_pruebas": [
            "Pruebas Unitarias - Modelos",
            "Pruebas Unitarias - Vistas",
            "Pruebas de Integración",
            "Pruebas Funcionales",
            "Pruebas de Rendimiento",
            "Pruebas de Seguridad"
        ]
    }
    
    # Crear directorio para reportes si no existe
    os.makedirs('test_reports', exist_ok=True)
    
    # Guardar reporte JSON
    filename = f"test_reports/test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n📄 Reporte guardado en: {filename}")
    
    # Generar reporte de texto
    text_filename = filename.replace('.json', '.txt')
    with open(text_filename, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("REPORTE DE PRUEBAS - SISTEMA DE DETECCIÓN DE OBJETOS\n")
        f.write("="*70 + "\n\n")
        f.write(f"Fecha de ejecución: {report['fecha']}\n")
        f.write(f"Resultado: {report['resultado']}\n")
        f.write(f"Fallas encontradas: {report['fallas']}\n\n")
        f.write("Tipos de pruebas ejecutadas:\n")
        for i, test_type in enumerate(report['tipos_pruebas'], 1):
            f.write(f"  {i}. {test_type}\n")
        f.write("\n" + "="*70 + "\n")
        
        if failures == 0:
            f.write("\n✅ TODAS LAS PRUEBAS PASARON EXITOSAMENTE\n")
            f.write("\nEl sistema cumple con todos los requisitos de calidad:\n")
            f.write("- Funcionalidad correcta de los módulos\n")
            f.write("- Integración entre componentes validada\n")
            f.write("- Casos de uso funcionan correctamente\n")
            f.write("- Rendimiento dentro de parámetros aceptables\n")
            f.write("- Seguridad básica implementada\n")
        else:
            f.write(f"\n❌ SE ENCONTRARON {failures} FALLAS\n")
            f.write("\nSe requiere revisión y corrección de los componentes afectados.\n")
    
    print(f"📄 Reporte de texto guardado en: {text_filename}")

def run_specific_test_suite(suite_name):
    """Ejecutar una suite específica de pruebas"""
    test_map = {
        "unitarias": "detection.tests.DetectionModelUnitTests detection.tests.DetectionViewsUnitTests",
        "integracion": "detection.tests.DetectionIntegrationTests",
        "funcionales": "detection.tests.DetectionFunctionalTests",
        "rendimiento": "detection.tests.DetectionPerformanceTests",
        "seguridad": "detection.tests.DetectionSecurityTests"
    }
    
    if suite_name not in test_map:
        print(f"❌ Suite '{suite_name}' no encontrada")
        print(f"Suites disponibles: {', '.join(test_map.keys())}")
        return
    
    print(f"\n🧪 Ejecutando pruebas: {suite_name.upper()}\n")
    
    TestRunner = get_runner(settings)
    test_runner = TestRunner(verbosity=2, interactive=False, keepdb=False)
    
    failures = test_runner.run_tests(test_map[suite_name].split())
    
    if failures == 0:
        print(f"\n✅ Pruebas {suite_name} completadas exitosamente")
    else:
        print(f"\n❌ Pruebas {suite_name} con {failures} fallas")

def show_menu():
    """Mostrar menú interactivo"""
    while True:
        print("\n" + "="*70)
        print("🧪 SISTEMA DE PRUEBAS")
        print("="*70)
        print("\n1. Ejecutar TODAS las pruebas")
        print("2. Ejecutar solo pruebas UNITARIAS")
        print("3. Ejecutar solo pruebas de INTEGRACIÓN")
        print("4. Ejecutar solo pruebas FUNCIONALES")
        print("5. Ejecutar solo pruebas de RENDIMIENTO")
        print("6. Ejecutar solo pruebas de SEGURIDAD")
        print("7. Ver reportes anteriores")
        print("8. Salir")
        
        choice = input("\nSelecciona una opción (1-8): ").strip()
        
        if choice == '1':
            generate_test_report()
        elif choice == '2':
            run_specific_test_suite('unitarias')
        elif choice == '3':
            run_specific_test_suite('integracion')
        elif choice == '4':
            run_specific_test_suite('funcionales')
        elif choice == '5':
            run_specific_test_suite('rendimiento')
        elif choice == '6':
            run_specific_test_suite('seguridad')
        elif choice == '7':
            show_previous_reports()
        elif choice == '8':
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("\n❌ Opción no válida")

def show_previous_reports():
    """Mostrar reportes anteriores"""
    reports_dir = 'test_reports'
    
    if not os.path.exists(reports_dir):
        print("\n📂 No hay reportes anteriores")
        return
    
    txt_files = [f for f in os.listdir(reports_dir) if f.endswith('.txt')]
    
    if not txt_files:
        print("\n📂 No hay reportes anteriores")
        return
    
    print("\n📚 Reportes anteriores:")
    txt_files.sort(reverse=True)
    
    for i, filename in enumerate(txt_files[:5], 1):  # Mostrar últimos 5
        filepath = os.path.join(reports_dir, filename)
        print(f"\n{i}. {filename}")
        print("-" * 50)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            # Leer primeras líneas
            lines = f.readlines()[:15]
            for line in lines:
                print(line.rstrip())

if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Modo comando
        if sys.argv[1] == '--all':
            generate_test_report()
        elif sys.argv[1] == '--suite' and len(sys.argv) > 2:
            run_specific_test_suite(sys.argv[2])
        else:
            print("Uso: python run_tests.py [--all | --suite <nombre>]")
            print("Suites disponibles: unitarias, integracion, funcionales, rendimiento, seguridad")
    else:
        # Modo interactivo
        show_menu()