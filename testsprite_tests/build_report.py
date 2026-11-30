"""Completa el informe con los resultados reales y la revisión de evidencias."""
import re
from pathlib import Path

root = Path(__file__).parent
raw = (root / 'tmp' / 'raw_report.md').read_text(encoding='utf-8')
groups = {
    'Autenticación y registro': ['TC003', 'TC004', 'TC010', 'TC012', 'TC026', 'TC028'],
    'Reportes, privacidad y ubicación': ['TC001', 'TC006', 'TC014', 'TC019', 'TC023'],
    'Operación municipal y recursos': ['TC005', 'TC008', 'TC021'],
    'Personas e indicadores': ['TC016', 'TC022'],
}
notes = {
    'TC001': 'TestSprite informa creación de reporte con ubicación confirmada. No implica cobertura de fotografías ni de todos los campos inválidos.',
    'TC003': 'Inicio de sesión ciudadano y acceso al panel aprobados en esta ejecución.',
    'TC004': 'Registro y acceso posterior al panel aprobados con datos sintéticos.',
    'TC005': 'No se completó la asignación. Hay interferencia entre pruebas: TC021 editó TST-002 y lo dejó De baja mientras TC005 esperaba encontrarlo disponible. La ausencia del vehículo es compatible con el filtro de disponibilidad. Repetir con un vehículo exclusivo antes de atribuir un defecto a la aplicación.',
    'TC006': 'Acceso al reporte de otro ciudadano bloqueado. El backend local registró 403 para /api/reportes/2.',
    'TC008': 'Flujo de inicio, observación y finalización de la atención aprobado por TestSprite. Finalizar una atención no equivale a resolver el reporte.',
    'TC010': 'Cierre de sesión aprobado.',
    'TC012': 'Rechazo de credenciales incorrectas aprobado.',
    'TC014': 'Listado y apertura de detalle autorizados aprobados.',
    'TC016': 'Creación y edición de una persona observadas en el script. No se certifica eliminación ni el CRUD completo.',
    'TC019': 'Caso no concluyente para la confirmación: el script seleccionó el valor vacío del tipo de residuo (select_option("")), por lo que el formulario mostró primero el error general de campos obligatorios. El envío quedó bloqueado, pero no se aisló la validación de ubicación. Repetir seleccionando un tipo válido.',
    'TC021': 'TestSprite lo marcó aprobado, pero el script editó TST-002 y lo dejó De baja: valida ese cambio de estado, no la creación de un vehículo anunciada en el título. Además afectó TC005.',
    'TC022': 'Consulta de indicadores por período aprobada.',
    'TC023': 'Caso mal dirigido: el script abrió /registro y buscó coordenadas allí. Los controles de ubicación están en /nuevo-reporte. No demuestra un fallo del mapa; debe corregirse el recorrido y repetirse.',
    'TC026': 'Continuación manual del registro tras indisponibilidad del proveedor de DNI aprobada. Las credenciales de proveedores estaban deliberadamente desactivadas en este entorno.',
    'TC028': 'Validación de longitud incorrecta del DNI aprobada.',
}
blocks = {}
for block in re.split(r'(?=#### Test TC\d+)', raw):
    match = re.match(r'#### Test (TC\d+)', block)
    if match:
        case = match.group(1)
        block = block.split('## 3️⃣')[0].strip().rstrip('-').strip()
        blocks[case] = block.replace('{{TODO:AI_ANALYSIS}}.', notes[case])
lines = ['# Informe de pruebas TestSprite', '', '## 1️⃣ Document Metadata', '',
         '- Proyecto: Gestión-Residuos.', '- Fecha: 30/11/2026.',
         '- Ejecución: TestSprite MCP mediante Codex; aplicación compilada local en localhost:4200, backend local en 8001 y PostgreSQL temporal con datos sintéticos.',
         '- Alcance: 16 casos seleccionados de un plan de 28. Sin cambios en Render ni en Supabase de producción.',
         '- Evidencia: resultados remotos enlazados en cada caso y scripts exportados. Los estados son los informados por TestSprite; el análisis distingue limitaciones de los casos.', '',
         '## 2️⃣ Requirement Validation Summary', '']
for name, cases in groups.items():
    lines += ['### ' + name, '']
    for case in cases:
        lines += [blocks[case], '', '---', '']
lines += ['## 3️⃣ Coverage & Matching Metrics', '',
          '- Ejecutados: 16/28 casos del plan (57,14 % de los casos, no cobertura de código).',
          '- Resultado bruto TestSprite: 13 aprobados y 3 fallidos; aprobación 81,25 %.', '',
          '| Requisito | Ejecutados | Aprobados | Fallidos |',
          '|---|---:|---:|---:|',
          '| Autenticación y registro | 6 | 6 | 0 |',
          '| Reportes, privacidad y ubicación | 5 | 3 | 2 |',
          '| Operación municipal y recursos | 3 | 2 | 1 |',
          '| Personas e indicadores | 2 | 2 | 0 |',
          '| Total | 16 | 13 | 3 |', '',
          '## 4️⃣ Key Gaps / Risks', '',
          '- TC005 requiere aislamiento de datos respecto de TC021. No se confirmó un defecto de asignación.',
          '- TC019 requiere completar todos los campos salvo confirmación para aislar esa regla.',
          '- TC023 requiere navegar a Nuevo reporte tras iniciar sesión.',
          '- TC021 no cubrió la creación de vehículos aunque su título lo indica. TC016 no cubrió eliminación.',
          '- Quedan 12 casos del plan sin ejecutar; no se certifican cobertura completa, diseño móvil, todos los permisos ni todos los flujos.',
          '- El proveedor real de DNI, geocodificación y el despliegue público no se validaron con esta campaña local.',
          '- Los scripts exportados contienen credenciales exclusivamente sintéticas de esta base local; no deben reemplazarse por claves de producción.',
          '- Este informe no cambia estados para convertir casos fallidos en aprobados. Una segunda ronda deberá corregir los casos indicados y conservar su propia evidencia.', '']
(root / 'testsprite-mcp-test-report.md').write_text('\n'.join(lines), encoding='utf-8')
print('Informe guardado: 16 casos; 13 aprobados, 3 fallidos; sin marcadores pendientes.')
