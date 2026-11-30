# Informe de pruebas TestSprite

## 1️⃣ Document Metadata

- Proyecto: Gestión-Residuos.
- Fecha: 30/11/2026.
- Ejecución: TestSprite MCP mediante Codex; aplicación compilada local en localhost:4200, backend local en 8001 y PostgreSQL temporal con datos sintéticos.
- Alcance: 16 casos seleccionados de un plan de 28. Sin cambios en Render ni en Supabase de producción.
- Evidencia: resultados remotos enlazados en cada caso y scripts exportados. Los estados son los informados por TestSprite; el análisis distingue limitaciones de los casos.

## 2️⃣ Requirement Validation Summary

### Autenticación y registro

#### Test TC003 Citizen logs in and reaches the dashboard
- **Test Code:** [TC003_Citizen_logs_in_and_reaches_the_dashboard.py](./TC003_Citizen_logs_in_and_reaches_the_dashboard.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/82ab227c-0076-4d4b-b7e9-ddef14e0853e
- **Status:** ✅ Passed
- **Analysis / Findings:** Inicio de sesión ciudadano y acceso al panel aprobados en esta ejecución.

---

#### Test TC004 Citizen can register and reach the protected dashboard
- **Test Code:** [TC004_Citizen_can_register_and_reach_the_protected_dashboard.py](./TC004_Citizen_can_register_and_reach_the_protected_dashboard.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/8c7ec9ed-48fb-4c1b-ba0d-d80753cde48a
- **Status:** ✅ Passed
- **Analysis / Findings:** Registro y acceso posterior al panel aprobados con datos sintéticos.

---

#### Test TC010 Logged-in user signs out successfully
- **Test Code:** [TC010_Logged_in_user_signs_out_successfully.py](./TC010_Logged_in_user_signs_out_successfully.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/8d43f673-ccc8-477c-a477-b0b3d66d2a51
- **Status:** ✅ Passed
- **Analysis / Findings:** Cierre de sesión aprobado.

---

#### Test TC012 Citizen cannot log in with invalid credentials
- **Test Code:** [TC012_Citizen_cannot_log_in_with_invalid_credentials.py](./TC012_Citizen_cannot_log_in_with_invalid_credentials.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/f7b3a59e-b89c-43ba-833f-fea4a246deb5
- **Status:** ✅ Passed
- **Analysis / Findings:** Rechazo de credenciales incorrectas aprobado.

---

#### Test TC026 Continue registration after optional DNI lookup is unavailable
- **Test Code:** [TC026_Continue_registration_after_optional_DNI_lookup_is_unavailable.py](./TC026_Continue_registration_after_optional_DNI_lookup_is_unavailable.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/2c08a7f7-aa42-4f1e-9a66-44052589d125
- **Status:** ✅ Passed
- **Analysis / Findings:** Continuación manual del registro tras indisponibilidad del proveedor de DNI aprobada. Las credenciales de proveedores estaban deliberadamente desactivadas en este entorno.

---

#### Test TC028 Reject invalid DNI length during registration
- **Test Code:** [TC028_Reject_invalid_DNI_length_during_registration.py](./TC028_Reject_invalid_DNI_length_during_registration.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/f909f029-d56d-4367-8482-ca14df757d47
- **Status:** ✅ Passed
- **Analysis / Findings:** Validación de longitud incorrecta del DNI aprobada.

---

### Reportes, privacidad y ubicación

#### Test TC001 Citizen creates a report with confirmed location
- **Test Code:** [TC001_Citizen_creates_a_report_with_confirmed_location.py](./TC001_Citizen_creates_a_report_with_confirmed_location.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/f3c29544-6102-4462-bc9f-df073dabb511
- **Status:** ✅ Passed
- **Analysis / Findings:** TestSprite informa creación de reporte con ubicación confirmada. No implica cobertura de fotografías ni de todos los campos inválidos.

---

#### Test TC006 Citizen cannot open another citizen's report detail
- **Test Code:** [TC006_Citizen_cannot_open_another_citizens_report_detail.py](./TC006_Citizen_cannot_open_another_citizens_report_detail.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/4c8bcc6c-6904-41ef-9cd2-4e4771ff335f
- **Status:** ✅ Passed
- **Analysis / Findings:** Acceso al reporte de otro ciudadano bloqueado. El backend local registró 403 para /api/reportes/2.

---

#### Test TC014 Authorized user browses reports and opens a report detail
- **Test Code:** [TC014_Authorized_user_browses_reports_and_opens_a_report_detail.py](./TC014_Authorized_user_browses_reports_and_opens_a_report_detail.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/03151f4d-c582-46ad-a878-b73dbf421be3
- **Status:** ✅ Passed
- **Analysis / Findings:** Listado y apertura de detalle autorizados aprobados.

---

#### Test TC019 Citizen cannot submit a report without confirming the location
- **Test Code:** [TC019_Citizen_cannot_submit_a_report_without_confirming_the_location.py](./TC019_Citizen_cannot_submit_a_report_without_confirming_the_location.py)
- **Test Error:** TEST FAILURE

Submitting the report without confirming the location did not show a location-specific validation error. The form remained open and displayed a generic message asking for the waste type, description, reference, and coordinates.

Observations:
- The location confirmation checkbox remained unchecked.
- The red message read “Completa el tipo de residuo, descripción, referencia y coordenadas.”
- No location confirmation validation message was visible.
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/13464a38-dc54-459c-8862-e58b6fa9042d
- **Status:** ❌ Failed
- **Analysis / Findings:** Caso no concluyente para la confirmación: el script seleccionó el valor vacío del tipo de residuo (select_option("")), por lo que el formulario mostró primero el error general de campos obligatorios. El envío quedó bloqueado, pero no se aisló la validación de ubicación. Repetir seleccionando un tipo válido.

---

#### Test TC023 Confirm manual coordinates when the map is unavailable
- **Test Code:** [TC023_Confirm_manual_coordinates_when_the_map_is_unavailable.py](./TC023_Confirm_manual_coordinates_when_the_map_is_unavailable.py)
- **Test Error:** TEST FAILURE

Citizen registration does not provide a way to enter coordinates manually or confirm a location.

Observations:
- The registration form shows personal details, password, consent, and account creation fields.
- No address, coordinate, map, or location-confirmation controls are visible.
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/caa5af19-82d9-407c-8365-de4b8b764916
- **Status:** ❌ Failed
- **Analysis / Findings:** Caso mal dirigido: el script abrió /registro y buscó coordenadas allí. Los controles de ubicación están en /nuevo-reporte. No demuestra un fallo del mapa; debe corregirse el recorrido y repetirse.

---

### Operación municipal y recursos

#### Test TC005 Administrator can approve a report, set priority, and assign resources
- **Test Code:** [TC005_Administrator_can_approve_a_report_set_priority_and_assign_resources.py](./TC005_Administrator_can_approve_a_report_set_priority_and_assign_resources.py)
- **Test Error:** TEST FAILURE

The report could not be assigned to the available vehicle because it was not offered in the assignment form. The assignment was not saved, so the assigned workflow could not be verified.

Observations:
- “Equipo TestSprite disponible” was selected as the crew.
- The vehicle field offered only “TST-001 · Prueba” (besides the placeholder); the available “TST-002” was not listed.
- The report detail still showed no assignments registered.
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/4a62ed93-0645-4820-a42c-2cf265391bbf
- **Status:** ❌ Failed
- **Analysis / Findings:** No se completó la asignación. Hay interferencia entre pruebas: TC021 editó TST-002 y lo dejó De baja mientras TC005 esperaba encontrarlo disponible. La ausencia del vehículo es compatible con el filtro de disponibilidad. Repetir con un vehículo exclusivo antes de atribuir un defecto a la aplicación.

---

#### Test TC008 Crew member can start, update, and finish an assigned intervention
- **Test Code:** [TC008_Crew_member_can_start_update_and_finish_an_assigned_intervention.py](./TC008_Crew_member_can_start_update_and_finish_an_assigned_intervention.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/f3036088-3c72-4a10-a1de-e2e8a8537e89
- **Status:** ✅ Passed
- **Analysis / Findings:** Flujo de inicio, observación y finalización de la atención aprobado por TestSprite. Finalizar una atención no equivale a resolver el reporte.

---

#### Test TC021 Administrator can create a vehicle and see its availability updated
- **Test Code:** [TC021_Administrator_can_create_a_vehicle_and_see_its_availability_updated.py](./TC021_Administrator_can_create_a_vehicle_and_see_its_availability_updated.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/a5956736-7c56-4634-853b-8611086ddf4d
- **Status:** ✅ Passed
- **Analysis / Findings:** TestSprite lo marcó aprobado, pero el script editó TST-002 y lo dejó De baja: valida ese cambio de estado, no la creación de un vehículo anunciada en el título. Además afectó TC005.

---

### Personas e indicadores

#### Test TC016 Administrator can manage people records from the protected workspace
- **Test Code:** [TC016_Administrator_can_manage_people_records_from_the_protected_workspace.py](./TC016_Administrator_can_manage_people_records_from_the_protected_workspace.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/f665d864-5694-4411-afc9-6fe5c7c1a296
- **Status:** ✅ Passed
- **Analysis / Findings:** Creación y edición de una persona observadas en el script. No se certifica eliminación ni el CRUD completo.

---

#### Test TC022 Administrator can view period-based indicators
- **Test Code:** [TC022_Administrator_can_view_period_based_indicators.py](./TC022_Administrator_can_view_period_based_indicators.py)
- **Test Visualization and Result:** https://www.testsprite.com/dashboard-v3/o/d77e60f4-9c2d-52ae-8f93-905f0a141282/projects/mcp/28524e6e-a561-59f5-9694-81c29a676d83/test/e415f194-4914-458d-babf-c50e9f28db77
- **Status:** ✅ Passed
- **Analysis / Findings:** Consulta de indicadores por período aprobada.

---

## 3️⃣ Coverage & Matching Metrics

- Ejecutados: 16/28 casos del plan (57,14 % de los casos, no cobertura de código).
- Resultado bruto TestSprite: 13 aprobados y 3 fallidos; aprobación 81,25 %.

| Requisito | Ejecutados | Aprobados | Fallidos |
|---|---:|---:|---:|
| Autenticación y registro | 6 | 6 | 0 |
| Reportes, privacidad y ubicación | 5 | 3 | 2 |
| Operación municipal y recursos | 3 | 2 | 1 |
| Personas e indicadores | 2 | 2 | 0 |
| Total | 16 | 13 | 3 |

## 4️⃣ Key Gaps / Risks

- TC005 requiere aislamiento de datos respecto de TC021. No se confirmó un defecto de asignación.
- TC019 requiere completar todos los campos salvo confirmación para aislar esa regla.
- TC023 requiere navegar a Nuevo reporte tras iniciar sesión.
- TC021 no cubrió la creación de vehículos aunque su título lo indica. TC016 no cubrió eliminación.
- Quedan 12 casos del plan sin ejecutar; no se certifican cobertura completa, diseño móvil, todos los permisos ni todos los flujos.
- El proveedor real de DNI, geocodificación y el despliegue público no se validaron con esta campaña local.
- Los scripts exportados contienen credenciales exclusivamente sintéticas de esta base local; no deben reemplazarse por claves de producción.
- Este informe no cambia estados para convertir casos fallidos en aprobados. Una segunda ronda deberá corregir los casos indicados y conservar su propia evidencia.
