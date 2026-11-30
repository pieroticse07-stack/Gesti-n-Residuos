# PRD — Sistema web de gestión de residuos sólidos de Huancayo

## 1. Propósito y estado del documento

Este documento describe el producto Huancayo Limpio y los criterios para probar su implementación en las carpetas `frontend` y `backend` de este repositorio. El ámbito inicial es Huancayo, Junín; los límites de atención deberán acordarse con la municipalidad antes del piloto.

El producto permite que los ciudadanos comuniquen acumulaciones de residuos y que el administrador municipal revise los reportes, apruebe o rechace su atención, establezca prioridades y coordine las cuadrillas hasta validar la resolución.

**Revisión del documento:** 30 de noviembre de 2026. La rama de preparación es `pruebas-testsprite`.

**Estado comprobado en el código:** CRUD de Persona, registro y login, sesiones y roles, reportes con ubicación confirmada y foto opcional, revisión municipal, prioridades, cuadrillas e integrantes, vehículos, asignaciones, avances, resolución, historiales, catálogos e indicadores. El frontend utiliza Angular con Signal Forms, Bootstrap 5 y Leaflet; el backend utiliza FastAPI y psycopg para PostgreSQL alojado en Supabase. La existencia del código no acredita que todos los escenarios hayan superado una ejecución de TestSprite.

**Producción existente:** el frontend y el backend ya están desplegados en Render. Este documento no ordena volver a crearlos ni permite usar sus datos para pruebas de escritura. La preparación del PRD no configura por sí sola una base de pruebas ni inicia los servidores.

**Guía académica:** se toma como referencia el documento «semana 14 todo lo hablado desarrollo web»: PRD orientado al producto, PostgreSQL/Supabase con psycopg y Session Pooler, MCP en la carpeta que agrupa frontend y backend, ambos servidores levantados y ejecución en un entorno de pruebas. La integración elegida para este proyecto es Codex; las capturas del profesor usan otro cliente. Sus puertos y nombres de archivos deben adaptarse a este repositorio.

## 2. Problemática

Atender un punto de acumulación de residuos requiere localizarlo, conocer el incidente, determinar su competencia y prioridad, asignar recursos y confirmar el resultado. El proyecto busca organizar esta información y permitir al ciudadano conocer qué ocurrió con su reporte.

Las dificultades específicas del proceso actual se contrastarán con tres entrevistas: un ciudadano, un responsable municipal y un integrante o coordinador de cuadrilla. No se consideran realizadas ni se atribuyen resultados a estas entrevistas.

## 3. Objetivos del producto

- Facilitar reportes con tipo de residuo, descripción y ubicación confirmada.
- Permitir la revisión y aprobación o rechazo municipal con trazabilidad.
- Coordinar prioridades, cuadrillas y vehículos disponibles.
- Conservar el seguimiento de las intervenciones hasta la resolución validada.
- Apoyar el ODS 11 y, de manera complementaria, el ODS 12 mediante información útil para la gestión de residuos. El funcionamiento del software no demuestra por sí solo reducción de contaminación o residuos.

## 4. Usuarios y significado de las entidades

`PERSONA` y `USUARIO_SISTEMA` no representan dos clases diferentes de personas:

- **PERSONA:** datos personales: nombres, apellidos, DNI y teléfono.
- **USUARIO_SISTEMA:** cuenta vinculada a una persona: correo, contraseña almacenada como hash y rol.
- **ROL:** permisos que distinguen al ciudadano, administrador municipal e integrante de cuadrilla.

| Actor | Responsabilidad |
| --- | --- |
| Ciudadano | Crear su cuenta, enviar reportes y consultar únicamente sus reportes y seguimiento. |
| Administrador municipal | Revisar, aprobar o rechazar reportes; priorizar; asignar recursos; validar la resolución; administrar catálogos y cuentas autorizadas. |
| Integrante o coordinador de cuadrilla | Consultar las tareas de su cuadrilla vigente y registrar inicio, observaciones y finalización. |

El registro público creará exclusivamente cuentas de ciudadano. El rol administrador municipal no podrá elegirse en el formulario público. Las cuentas de personal y sus permisos se asignarán por un procedimiento administrativo controlado.

## 5. Alcance

### Incluido

- Login, cierre de sesión y autorización por rol.
- Registro de personas y cuentas ciudadanas.
- Consulta de DNI con ApisPeru como apoyo al formulario.
- Ubicación de incidentes con Leaflet, mapas y búsqueda de direcciones de Geoapify, GPS opcional y alternativa manual.
- Reportes ciudadanos y seguimiento propio.
- Revisión, aprobación o rechazo municipal con motivo.
- Catálogos, prioridades, cuadrillas, integrantes y vehículos.
- Asignación y reasignación de recursos con historial.
- Registro de ejecución y validación municipal de la resolución.
- Consultas, mapa operativo e indicadores básicos.
- Una fotografía opcional por reporte, con acceso autorizado y eliminación de metadatos en el backend.

### Fuera del alcance inicial

- Optimización automática de rutas y seguimiento GPS continuo.
- Mediciones automáticas de toneladas recogidas.
- Facturación, pagos y sanciones.
- Integración institucional con OEFA o plataformas municipales existentes.
- Notificaciones por SMS, correo o WhatsApp; el seguimiento inicial se consultará dentro del sistema.
- Múltiples fotografías por reporte, documentos, videos y otros archivos adjuntos.
- Recuperación automática de contraseña por correo y notificaciones externas.

## 6. Flujo y estados

1. El ciudadano inicia sesión y envía un reporte completo.
2. El reporte queda **pendiente de revisión**, sin recursos asignados.
3. El administrador verifica información y competencia territorial.
4. El administrador **aprueba** o **rechaza**, registrando responsable, fecha y motivo.
5. Si se aprueba, determina prioridad y asigna cuadrilla y vehículo disponibles.
6. La cuadrilla inicia y finaliza su intervención, registrando observaciones.
7. El administrador revisa el resultado y confirma la resolución o programa una nueva intervención.
8. El ciudadano consulta la decisión y el avance de su reporte.

### Dos estados independientes

| Dimensión | Valores | Significado |
| --- | --- | --- |
| Revisión | Pendiente, aprobado, rechazado | Decisión municipal sobre el reporte. |
| Atención | Pendiente, en proceso, resuelto | Avance de la limpieza, aplicable al reporte aprobado. |

Un reporte aprobado puede seguir pendiente de atención. Un rechazo no significa que el incidente haya sido resuelto. Antes de aprobarse, el estado de atención se mostrará como **no aplica**, sin contabilizarlo entre los pendientes de limpieza.

El resultado territorial será pendiente, dentro o fuera del ámbito. Un punto fuera del ámbito no generará una asignación local. Si se revisa una decisión o se reabre un caso, se conservará el motivo y el historial; no se sobrescribirá la decisión anterior.

## 7. Reglas de negocio

1. El DNI y el correo de cuenta serán únicos; una persona tendrá como máximo una cuenta.
2. Solo un ciudadano autenticado podrá enviar reportes vinculados a su cuenta.
3. Cada reporte incluirá tipo de residuo activo, descripción, coordenadas válidas y referencia.
4. El ciudadano confirmará el punto del incidente; no se asumirá que coincide con la ubicación de su dispositivo.
5. Los nuevos reportes estarán pendientes de revisión. Solo el administrador municipal podrá aprobarlos o rechazarlos.
6. Cada decisión de revisión conservará fecha, responsable y motivo. Un reporte rechazado no podrá recibir asignaciones.
7. La asignación requerirá aprobación, validación territorial dentro del ámbito y prioridad definida.
8. Cada establecimiento o cambio de prioridad conservará fecha, responsable y motivo.
9. Solo se asignarán cuadrillas vigentes y vehículos operativos sin fecha de baja.
10. No se confirmarán asignaciones simultáneas incompatibles para una cuadrilla o vehículo. El inicio y fin de vigencia de una asignación deberán permitir comprobar sus intervalos.
11. Las reasignaciones conservarán recursos anteriores, responsable, vigencia y motivo.
12. El inicio de una atención no será anterior a su asignación; la finalización no será anterior al inicio.
13. Una intervención finalizada por la cuadrilla no resolverá automáticamente el reporte: se requiere validación municipal y ausencia de atenciones abiertas.
14. Cada cambio de estado y su historial se confirmarán en una misma transacción.
15. La posible duplicidad se revisará por el administrador. No se eliminarán reportes automáticamente; la relación con un original no admitirá ciclos.
16. Los registros con antecedentes relacionados se desactivarán o darán de baja, conservando su historial.
17. La pertenencia vigente a una cuadrilla determinará el acceso a sus tareas; pertenecer históricamente no otorgará acceso actual.
18. ApisPeru apoyará la captura de datos, pero una consulta de DNI no autenticará ni demostrará la titularidad de una persona.
19. Las consultas externas no guardarán personas ni enviarán reportes automáticamente.
20. Los indicadores distinguirán decisiones de revisión, reportes y atenciones. No se informarán toneladas recogidas a partir de la capacidad de un vehículo.

## 8. Requerimientos funcionales

### RF01. Gestión de personas

El sistema deberá permitir:

- Registrar, consultar y actualizar nombres, apellidos, DNI y teléfono.
- Consultar el DNI mediante ApisPeru y presentar los datos disponibles para confirmación.
- Completar los datos manualmente cuando la consulta no tenga resultado o falle.
- Evitar DNI duplicados y conservar los antecedentes de personas con operaciones relacionadas.

**Aceptación:** la consulta no guarda por sí sola; el teléfono se captura manualmente y un fallo externo no borra el formulario.

### RF02. Cuentas, login y permisos

El sistema deberá permitir:

- Registrar una cuenta ciudadana vinculada a una persona.
- Iniciar y cerrar sesión, y consultar la identidad y permisos de la sesión actual.
- Restringir las pantallas y operaciones según rol y propiedad de los datos.
- Administrar las cuentas del personal mediante acceso municipal autorizado.

**Aceptación:** un ciudadano no puede consultar datos privados ajenos, aprobar reportes ni asignarse un rol administrativo mediante peticiones directas. Al cerrar sesión, su sesión deja de autorizar operaciones. El login recibe `correo` y `password`; usa una cookie de sesión, no un token Bearer ni Supabase Auth. El registro solicita nombres y apellidos de hasta 100 caracteres, DNI de ocho dígitos, teléfono de nueve dígitos, correo y contraseña de 10 a 128 caracteres; el frontend requiere confirmar los datos. Los identificadores se generan en la base de datos.

### RF03. Registro y ubicación de reportes

El sistema deberá permitir:

- Registrar tipo de residuo, descripción y dirección de referencia.
- Buscar una dirección con Geoapify, marcar o ajustar el punto en el mapa Leaflet y confirmarlo antes del envío.
- Usar GPS solo con permiso, manteniendo la selección manual si se deniega.
- Ingresar coordenadas y referencia manualmente si falla el servicio cartográfico.
- Mostrar código, fecha y estado pendiente de revisión después del registro.

**Aceptación:** no se enviará un reporte incompleto; si faltan coordenadas válidas se conservarán los datos del formulario durante la sesión para corregirlos. El tipo de residuo es un identificador positivo de un catálogo activo; descripción de 10 a 3000 caracteres; referencia de 5 a 500; latitud entre -90 y 90 y longitud entre -180 y 180. La confirmación del punto es una validación del frontend: cambiar coordenadas o seleccionar otra dirección exige confirmarlo otra vez. La API valida valores y permisos, pero no recibe un campo `confirmed`. Un reporte correcto devuelve su identificador y abre su detalle.

### RF04. Revisión, aprobación y priorización

El sistema deberá permitir al administrador municipal:

- Consultar y filtrar la bandeja de reportes.
- Registrar la validación territorial y sus observaciones.
- Aprobar o rechazar un reporte con motivo y consultar las decisiones previas.
- Establecer o modificar su prioridad conservando antecedentes.
- Revisar posibles duplicados y relacionarlos con un reporte original.

**Aceptación:** la decisión será visible para el reportante; no podrán asignarse recursos a un reporte rechazado, no aprobado o fuera del ámbito. Aprobar requiere validación territorial `dentro`. Una revisión no puede cambiarse cuando el reporte ya tiene atenciones registradas. Los motivos de revisión, prioridad, duplicidad y asignación tienen de 5 a 1500 caracteres.

### RF05. Gestión de cuadrillas e integrantes

El sistema deberá permitir:

- Registrar, consultar y actualizar cuadrillas.
- Vincular usuarios a una cuadrilla con inicio y fin de pertenencia.
- Consultar integrantes vigentes, disponibilidad y tareas asignadas.
- Dar de baja cuadrillas conservando antecedentes.

**Aceptación:** un integrante solo accede a las tareas autorizadas para su pertenencia vigente. Para vincularlo debe existir una cuenta activa con rol `cuadrilla`; no basta con tener una Persona registrada. Si el selector de integrantes no ofrece cuentas, se debe preparar una cuenta de personal de prueba con ese rol antes de evaluar el vínculo. Una cuadrilla de baja no admite nuevas pertenencias.

### RF06. Gestión de vehículos

El sistema deberá permitir:

- Registrar placa, marca, modelo, capacidad en toneladas y estado operativo.
- Consultar, actualizar y dar de baja vehículos.
- Consultar su disponibilidad según sus asignaciones vigentes.

**Aceptación:** no se asigna un vehículo de baja, no operativo o con asignación incompatible.

### RF07. Asignación de atenciones

El sistema deberá permitir:

- Asignar cuadrilla y vehículo disponibles a un reporte aprobado.
- Registrar responsable, fechas y vigencia de la asignación.
- Reasignar recursos con motivo, cerrando la vigencia anterior.
- Consultar el historial de asignaciones.

**Aceptación:** solicitudes concurrentes no generan asignaciones incompatibles y la reasignación conserva los recursos anteriores. La cuadrilla y el vehículo no pueden tener otra atención abierta. Solo se reasigna una atención que no haya comenzado ni finalizado. Una solicitud rechazada no debe dejar cambios ni historiales parciales.

### RF08. Ejecución y resolución

El sistema deberá permitir:

- Mostrar a la cuadrilla ubicación, referencia, descripción y prioridad.
- Registrar inicio, observaciones, impedimentos y finalización.
- Permitir al administrador validar la resolución o solicitar otra intervención.
- Reabrir un reporte con responsable y motivo cuando corresponda.

**Aceptación:** finalizar una intervención no equivale a resolver el reporte sin validación municipal.

### RF09. Seguimiento e historial

El sistema deberá permitir:

- Consultar al ciudadano sus decisiones de revisión y estados de atención.
- Mostrar fechas y observaciones destinadas al ciudadano.
- Consultar al personal autorizado responsables, decisiones e intervenciones.
- Conservar la secuencia histórica sin sobrescribir antecedentes.

**Aceptación:** el estado mostrado coincide con el último cambio persistido y no expone información privada de otros ciudadanos.

### RF10. Catálogos

El sistema deberá permitir:

- Registrar, consultar y actualizar tipos de residuos y prioridades.
- Administrar los estados conforme a las transiciones aprobadas.
- Desactivar opciones manteniendo sus relaciones anteriores.
- Ofrecer únicamente opciones activas en nuevas operaciones.

**Aceptación:** desactivar una opción no modifica los reportes anteriores ni permite borrar su historial. Los estados no podrán configurarse para omitir revisión o validación de cierre.

### RF11. Consultas e indicadores

El sistema deberá permitir:

- Mostrar reportes autorizados en mapa y lista con filtros equivalentes.
- Consultar pendientes de revisión, aprobados y rechazados por separado.
- Consultar reportes aprobados pendientes de limpieza, en proceso y resueltos.
- Consultar carga por cuadrilla y tiempos de atención usando fechas existentes.
- Mostrar periodo, filtros y fecha de actualización.

**Aceptación:** los resultados coinciden con los registros persistidos; un caso sin fecha de cierre no genera un tiempo de resolución ficticio.

La consulta actual de reportes devuelve como máximo los 1000 más recientes que
el usuario puede consultar. Los filtros de lista y mapa actúan sobre ese conjunto;
no se declara implementada paginación de todos los registros. Usar un conjunto
pequeño y conocido en la primera campaña y comprobar los indicadores contra los
datos de su periodo, sin confundir ese límite de lista con el total de la base.

### RF12. Evidencia fotográfica

- Adjuntar como máximo una foto opcional al crear un reporte, previsualizarla o quitarla antes de enviarlo.
- Aceptar JPG, PNG o WebP de hasta 5 MB; rechazar contenido inválido o superior a 20 megapíxeles en el backend.
- Convertir la imagen a JPEG, ajustar su tamaño a un máximo de 1600 × 1600 píxeles y retirar EXIF, GPS y otros metadatos. El resultado almacenado no supera 2 MB.
- Consultar la fotografía únicamente con la misma autorización requerida para leer el reporte.

**Aceptación:** un reporte sin foto puede registrarse. Una imagen inválida no deja un reporte parcialmente creado. Un usuario sin acceso al reporte no puede obtener su foto mediante una URL directa. El control de 5 MB corresponde al archivo original; el transporte JSON utiliza `imagenBase64`, que ocupa más bytes que el archivo.

## 9. Requerimientos no funcionales

Los umbrales siguientes son objetivos propuestos; deberán verificarse antes de declararlos cumplidos.

| Código | Requisito | Criterio de comprobación |
| --- | --- | --- |
| RNF01 | Usabilidad | En una prueba de tareas anterior al piloto, al menos el 90 % de los participantes completará un reporte sin ayuda en un máximo de 3 minutos. Las tres entrevistas exploratorias no acreditan esta medición. |
| RNF02 | Adaptabilidad | Formularios utilizables a 360, 768 y 1366 píxeles, sin pérdida de controles ni desplazamiento horizontal. |
| RNF03 | Rendimiento | Percentil 95 de consultas internas de hasta 100 registros menor o igual a 2 segundos con 20 usuarios concurrentes; documentar entorno y datos. Medir integraciones por separado. |
| RNF04 | Seguridad | HTTPS en producción, contraseñas con hash robusto, sesiones con expiración e invalidación y permisos comprobados en el servidor. Probar acceso cruzado y escalamiento de privilegios. |
| RNF05 | Privacidad | No mostrar DNI, teléfonos o correos en marcadores públicos ni registrarlos en logs. Token de ApisPeru y conexión SQL privados. La clave Geoapify se entrega al navegador para las teselas y debe restringirse según las opciones del proveedor; no se considera un secreto exclusivamente del servidor. La clave de TestSprite no se incorpora al frontend, al PRD ni al repositorio. |
| RNF06 | Integridad | Transacciones y restricciones de unicidad, referencias y concurrencia; probar fallos intermedios y doble asignación. |
| RNF07 | Fallos externos | El backend limita el timeout de conexión/lectura configurado por consulta externa a un máximo de 8 segundos; no se promete un tiempo total exacto del navegador, que incluye red y arranque del servicio. Debe ofrecer mensaje y alternativa manual sin perder el formulario. Evitar reintentos ilimitados y reenvíos automáticos de escrituras. |
| RNF08 | Accesibilidad | Formularios utilizables con teclado, foco visible, etiquetas y errores asociados; alternativa de lista al mapa. |
| RNF09 | Recuperación | Copia diaria, pérdida máxima objetivo de 24 horas y recuperación en 4 horas, comprobadas mediante restauración de prueba. La configuración depende del servicio contratado. |
| RNF10 | Mantenibilidad y operación | Separación por capas, pruebas pertinentes, configuración documentada sin secretos y revisión por pull request. Identificar errores de dependencias y entorno sin exponer datos personales. La observabilidad de duraciones, cuotas y alertas continúa como objetivo por verificar; no se declara implementada por escribir este PRD. |

## 10. Datos y compatibilidad con Supabase

### Persona ya existente

La tabla `public."Persona"` se define en `backend/src/migrations/001_persona.sql` y debe conservarse:

| Columna | Definición existente |
| --- | --- |
| idPersona | bigint, identidad autogenerada y clave primaria |
| nombres | varchar(100), obligatorio y no vacío |
| apellidos | varchar(100), obligatorio y no vacío |
| dni | varchar(8), obligatorio, único y de ocho dígitos |
| telefono | varchar(9), obligatorio y de nueve dígitos |

No eliminar ni recrear esta tabla para desarrollar los módulos nuevos. Las migraciones deberán preservar datos e identificadores. El borrado físico actual se limitará a personas sin vínculos cuando existan cuentas y reportes relacionados.

### Modelo definido por las migraciones

- Persona, USUARIO_SISTEMA y ROL: identidad, cuentas y permisos.
- SESION: sesiones opacas revocables y expiración; no es una tabla de Supabase Auth.
- REPORTE_INCIDENCIA, TIPO_RESIDUO, PRIORIDAD y ESTADO_REPORTE: incidente, clasificación y avance de atención.
- CUADRILLA, PERTENENCIA_CUADRILLA y VEHICULO_RECOLECTOR: personal y recursos.
- ATENCION_LIMPIEZA e HISTORIAL_ASIGNACION: intervenciones y asignaciones con vigencia.
- HISTORIAL_ESTADO_REPORTE e HISTORIAL_PRIORIDAD: cambios de atención y prioridad.
- HISTORIAL_REVISION_REPORTE: decisiones de aprobación o rechazo con reporte, resultado, responsable, fecha y motivo.
- FOTO_REPORTE: foto opcional vinculada de manera única a un reporte.
- MIGRACION_SISTEMA: control técnico de migraciones; no es una entidad que el usuario deba editar en la interfaz.

El modelo del repositorio comprende 18 tablas, contando la tabla técnica MIGRACION_SISTEMA. El conteo describe las migraciones revisadas y no sustituye una inspección del entorno que vaya a probarse. Se mantienen los nombres existentes, incluidos `"Persona"` y los identificadores camelCase; las notas de clase sobre snake_case no requieren renombrar una base ya utilizada por la aplicación.

REPORTE_INCIDENCIA conserva revisión, validación territorial y posible reporte original. ESTADO_REPORTE representa la atención y no la aprobación. Los catálogos incluyen actividad y los historiales preservan sus relaciones. Las restricciones e índices de disponibilidad complementan las validaciones del servicio para impedir dobles asignaciones.

Las migraciones están en `backend/src/migrations/`: Persona, flujo municipal, observaciones históricas, foto y función de consulta. `005_obtener_persona.sql` define `public.obtener_persona(bigint)`, una función SQL de solo lectura invocada por `PersonaRepository.get`. Su ejecución pública está revocada para `anon` y `authenticated`; la conexión privada del backend necesita los permisos correspondientes. Las demás operaciones no requieren una función SQL por tabla.

Antes de probar el CRUD de Persona en una base nueva deben aplicarse también las migraciones que necesita el código, incluida `obtener_persona`. No ejecutar migraciones automáticamente al iniciar el servidor ni aplicar las del entorno de pruebas sobre producción.

## 11. Arquitectura e integraciones

- **Arquitectura:** cliente-servidor con separación por capas entre presentación, lógica de aplicación y acceso a datos. Frontend y backend pertenecen al mismo repositorio y se despliegan como servicios separados.
- **Frontend:** Angular 22, Signal Forms y Bootstrap 5.3.9; componentes, interfaces y servicios HTTP. Leaflet 1.9.x muestra el mapa. La identidad visual es verde, con formularios adaptables y foco visible. Las versiones resueltas se consultan en `frontend/package-lock.json`.
- **Backend:** FastAPI con `apis`, `schemas`, `services` y `repositories`. Los esquemas validan el contrato; las API reciben y autorizan solicitudes; los servicios aplican reglas y coordinan transacciones; los repositorios ejecutan SQL parametrizado mediante psycopg. `WorkflowService` y `AuthRepository` reflejan la separación actual.
- **Persistencia:** PostgreSQL alojado en Supabase mediante Session Pooler y `DATABASE_URL` privada. La base se trata como BaaS; el acceso de negocio se hace a través del backend, sin entregar credenciales SQL al navegador.
- **Autenticación:** propia del backend, con PBKDF2 SHA-256, sal aleatoria y 600 000 iteraciones para contraseñas nuevas. Las sesiones opacas se almacenan como hash en SESION y llegan al navegador mediante la cookie HttpOnly `residuos_session`, SameSite=Lax, con duración configurable de 12 horas por defecto. El uso de Supabase no implica implementar Supabase Auth.
- **ApisPeru:** consulta de DNI a través del backend con token privado. Adaptar los datos confirmados a nombres y apellidos existentes; teléfono manual. Implementar conforme al contrato vigente del proveedor, sin prometer disponibilidad de todos los DNI.
- **Leaflet y Geoapify:** Leaflet dibuja el mapa con teselas de Geoapify; el backend consulta su geocodificación, con filtro de país Perú y preferencia de proximidad a Huancayo. Esto no valida automáticamente la jurisdicción municipal. La validación territorial es una decisión administrativa. GPS opcional y sin rastreo continuo.
- **Publicación existente:** frontend como Web Service Node y backend como Web Service Docker en Render. En el frontend compilado, las llamadas usan `/api` en el mismo origen y el servidor Node las reenvía a `BACKEND_URL`. Las pruebas no deben heredar por accidente su valor por defecto, que apunta al backend publicado.

Las claves, restricciones y disponibilidad de los proveedores se revisan por entorno. Este documento no contrata planes, activa servicios externos ni acredita disponibilidad permanente de ApisPeru o Geoapify.

## 12. Pantallas implementadas y acceso esperado

| Ruta | Pantalla | Acceso |
| --- | --- | --- |
| `/` | Portada | Público |
| `/registro` y `/ingresar` | Cuenta ciudadana y login | Público |
| `/panel` | Resumen según rol | Sesión iniciada |
| `/nuevo-reporte` | Formulario, foto y ubicación | Ciudadano |
| `/reportes` y `/reportes/:id` | Lista/mapa y detalle con decisiones, seguimiento y acciones autorizadas | Propietario, administrador o cuadrilla con pertenencia vigente aplicable |
| `/atenciones` | Tareas e inicio, observación y finalización | Administrador y cuadrilla autorizada |
| `/personas` y `/cuentas` | Personas y cuentas con roles | Administrador |
| `/cuadrillas` y `/vehiculos` | Recursos e integrantes | Administrador |
| `/catalogos` y `/indicadores` | Tipos, prioridades, estados e indicadores | Administrador |

Revisión, prioridad, asignación y cierre se realizan desde el detalle del reporte;
no se espera una ruta independiente llamada `/gestion-municipal`. La navegación
del frontend complementa la autorización obligatoria del backend.

## 13. Plan de validación del producto implementado

| Grupo | Alcance por validar | Condición mínima |
| --- | --- | --- |
| 1 | Modelo y migraciones del entorno de pruebas | Conservar relaciones, separar revisión y atención y disponer de obtener_persona sin modificar producción. |
| 2 | Login y permisos | Registro solo ciudadano; cuenta municipal provisionada de forma controlada; autorización probada en servidor. |
| 3 | Reporte ciudadano e integraciones | Datos completos y ubicación confirmada; errores externos con alternativa manual. |
| 4 | Revisión municipal | Aprobación o rechazo con motivo e historial, visibles al reportante. |
| 5 | Recursos y atención | Asignación sin incompatibilidades, ejecución de cuadrilla y resolución validada. |
| 6 | Seguimiento, indicadores y piloto | Historial íntegro, conteos correctos, pruebas de calidad y evaluación con usuarios. |

Las correcciones que resulten de la validación se desarrollan en una rama y se integran mediante pull request después de revisar los cambios y las pruebas existentes. Ni actualizar este PRD ni conectar el MCP declara aprobadas las pruebas. No se han ejecutado pruebas de TestSprite como parte de esta actualización documental.

### Escenario completo de aceptación

Un ciudadano crea su cuenta, inicia sesión y registra un punto de acumulación de residuos. El administrador revisa el caso, valida su competencia y lo aprueba con motivo. Después establece prioridad y asigna recursos disponibles. La cuadrilla registra inicio y finalización, y el administrador confirma la resolución. El ciudadano consulta la secuencia completa. Un reporte rechazado muestra su motivo y no permite iniciar una atención.

### Verificación

- Pruebas de contrato HTTP, validación, permisos, propiedad de reportes y transiciones.
- Pruebas de interfaz de login, formularios, decisiones y seguimiento.
- Pruebas de integridad y concurrencia en una base de pruebas.
- Integraciones externas simuladas en pruebas automatizadas y comprobaciones reales controladas.
- Tres entrevistas pendientes para contrastar necesidades; pruebas de tareas y rendimiento separadas de esas entrevistas.

## 14. Decisiones pendientes antes del piloto

- Acordar el ámbito territorial y los criterios municipales de prioridad, aprobación y rechazo.
- Validar operativamente la duración de sesión y definir recuperación de acceso; no existe un flujo de recuperación por correo en esta versión.
- Preparar cuentas de personal de prueba mediante el procedimiento administrativo existente y verificar sus permisos; no usar cuentas reales en pruebas automáticas.
- Comprobar que la visibilidad de historiales internos y públicos coincide con lo definido para cada rol.
- Validar intervalos de asignación, reapertura y revisión de decisiones mediante escenarios de prueba.
- Preparar la base aislada con las migraciones vigentes y revisar las condiciones de ApisPeru y Geoapify para las comprobaciones reales.
- Medir los objetivos de usabilidad, accesibilidad, rendimiento y recuperación antes de declararlos cumplidos.

## 15. Preparación de TestSprite según la guía de clase

### Estado y ubicación

El MCP de TestSprite se configura para Codex desde la raíz `Gestión-Residuos`,
que contiene `backend/`, `frontend/` y este `PRD.md`. No se configura como parte
del código Angular ni dentro de Render. La conexión MCP y la creación de una
API key no equivalen a ejecutar pruebas de la aplicación.

La configuración local es `.codex/config.toml` y el iniciador es
`.codex/testsprite-mcp.cjs`. La clave está en `.codex/.env.testsprite`, bajo
`TESTSPRITE_API_KEY`; nunca se copia su valor en este PRD, código, capturas,
informes ni commits. Los archivos de configuración propios de la laptop y de
credenciales están excluidos de Git. Esta descripción no sustituye verificar
la conexión cuando se vaya a iniciar una ejecución.

### Requisitos antes de autorizar una ejecución

1. Trabajar en `pruebas-testsprite` con el código que se pretende validar.
2. Preparar una base PostgreSQL/Supabase de pruebas separada, con Session Pooler
   y credenciales propias. Una rama Git o una URL localhost no aíslan los datos:
   `DATABASE_URL` debe apuntar realmente a la base de pruebas.
3. Aplicar explícitamente en esa base las migraciones del proyecto, incluida
   `005_obtener_persona.sql`, sin copiar cuentas, contraseñas, fotos ni reportes reales.
4. Configurar el backend de pruebas con sus orígenes permitidos y cookies
   compatibles con HTTP local o con el HTTPS del túnel que se use. No cambiar
   las opciones de seguridad del servicio publicado para resolver un fallo local.
5. Preparar cuentas de prueba distintas para ciudadano A, ciudadano B,
   administrador y cuadrilla. La segunda cuenta ciudadana permite probar acceso
   cruzado. El usuario de cuadrilla debe tener una pertenencia vigente a un equipo.
6. Mantener encendidos backend y frontend; comprobar primero su conectividad y
   el inicio de sesión manual contra los datos de pruebas.
7. Entregar este PRD actualizado a TestSprite y revisar su plan generado antes
   de ejecutar acciones de escritura, borrado o cambios de roles.

**Estado de estos requisitos:** la actualización del PRD no crea la base aislada,
las cuentas ni los datos iniciales y no afirma que los servidores estén corriendo.
Si falta ese entorno, se detiene la preparación antes de lanzar pruebas con datos.

### Servidores y puertos de este proyecto

| Componente | Carpeta y comando de desarrollo | Dirección local | Comprobación |
| --- | --- | --- | --- |
| Backend | Desde `backend/`: `uv run uvicorn backend.main:app --port 8001` | `http://localhost:8001` | `/health`, `/health/db`, `/docs` y `/openapi.json` |
| Frontend | Desde `frontend/`: `npm run start:dev` | `http://localhost:4200` | Portada, `/ingresar` y carga de formularios |

Los comandos anteriores son instrucciones para el operador, no una autorización
para ejecutarlos usando el `.env` de producción. En particular, `/health` solo
comprueba el proceso; `/health/db` comprueba el acceso a Persona y tampoco
certifica por sí solo que todas las tablas o funciones estén migradas. Que `/`
del backend devuelva 404 es esperable: no es una pantalla de inicio ni su ruta de salud.

La captura de la clase muestra 8001 en el asistente. En este repositorio, una
prueba **Frontend** usa 4200 y una prueba **Backend** usa 8001; no copiar un
puerto por coincidir con la captura. Para login, la ruta del frontend es `/ingresar`.

### Acceso desde el ejecutor de TestSprite

El frontend de desarrollo consulta `http://localhost:8001`. Si TestSprite ejecuta
el navegador fuera de esta laptop, ese localhost no identifica necesariamente
nuestro backend. Antes de iniciar la suite se debe comprobar cómo el ejecutor
alcanza ambos servicios y establecer las URL de pruebas que realmente puede usar.

Una alternativa disponible en el proyecto es compilar el frontend y servirlo
localmente con Node usando su proxy `/api`. En ese caso se deben establecer
explícitamente `BACKEND_URL` al backend **de pruebas**, `PORT=4200` y
`NODE_ENV=production` en el proceso local. Usar el modo de compilación de
producción no implica conectarse a los datos de producción. Omitir `BACKEND_URL`
es incorrecto para este ensayo: el valor por defecto del servidor apunta a Render.

Si se usa un túnel, su origen real debe estar autorizado en el backend de
pruebas y el navegador debe conservar la cookie de sesión. No resolver fallos
de CORS o cookies apuntando la suite al servicio publicado. La elección y
comprobación de esta topología sigue pendiente antes de la primera ejecución.

### Configuración de las dos campañas

- **Frontend:** probar navegación, formularios y flujos de usuario en el frontend
  de pruebas; aportar cuenta de prueba y este PRD. El alcance inicial es la base
  de código completa, no únicamente los archivos sin commit.
- **Backend:** probar las rutas `/api/...` en el backend de pruebas y utilizar
  `/openapi.json` como contrato. La sesión se obtiene por `POST /api/auth/login`
  y se conserva como cookie; no inventar autenticación Basic o Bearer.
- Las escrituras autenticadas del backend deben incluir un encabezado `Origin`
  permitido, incluso en pruebas HTTP sin navegador. Se espera 403 si una
  escritura con cookie omite ese origen o usa uno no autorizado.
- Evaluar las campañas por separado para poder distinguir fallos visuales,
  errores de API, datos iniciales faltantes y dependencias externas.

## 16. Datos y escenarios para la ejecución

### Datos iniciales controlados

- Roles activos `ciudadano`, `administrador` y `cuadrilla`; los estados del flujo
  son `pendiente`, `en proceso` y `resuelto` y no deben renombrarse ni desactivarse.
- Al menos un tipo de residuo y una prioridad activos, creados por migraciones
  o preparación explícita de la base de pruebas.
- Personas y cuentas ficticias con DNI y correos distintos. No consultar DNI
  sintéticos a ApisPeru: las pruebas deterministas simulan la integración o usan
  el registro manual; una consulta real es una comprobación controlada distinta.
- Una cuadrilla disponible con integrante vigente, otra cuadrilla sin integrantes
  para comprobar el estado vacío y vehículos con placas únicas de prueba.
- Reportes de ambos ciudadanos y casos con revisión pendiente, rechazo, aprobación
  y atenciones en distintas etapas. Guardar los ID devueltos por las API; nunca
  asumir que una persona, prioridad o cuadrilla tendrá un ID fijo.
- Una foto sintética válida y archivos inválidos de prueba; no usar fotografías
  ni documentos personales. La limpieza se limita a esos datos del entorno aislado.

### Matriz de aceptación prioritaria

| Caso | Objetivo | Resultado esperado |
| --- | --- | --- |
| TS01 | Registro y login válidos | Se crea únicamente una cuenta ciudadana y se abre `/panel`; login entrega cookie y datos públicos de la cuenta, nunca el hash de contraseña. |
| TS02 | Datos incompletos, DNI/correo duplicados o contraseña incorrecta | La interfaz permite corregir; la API distingue validación 422, conflicto 409 y credenciales incorrectas 401. |
| TS03 | Sesión ausente, cierre y separación de roles | Las rutas privadas requieren sesión; cerrar la sesión la invalida; ciudadano no puede realizar acciones municipales. |
| TS04 | Acceso cruzado entre ciudadanos | Ciudadano B no obtiene el detalle ni la fotografía del reporte de A; la API rechaza con 403. |
| TS05 | Confirmación de ubicación | Coordenadas válidas y referencia son obligatorias; sin confirmar el punto no se envía desde la interfaz; cambiarlo invalida la confirmación anterior. |
| TS06 | Alta de reporte y foto opcional | La API devuelve 201 y el ID; reporte e historial inicial se conservan juntos. Sin foto funciona; archivos inválidos no producen un alta parcial. |
| TS07 | Revisión y prioridad | Administrador aprueba solo dentro del ámbito, conserva motivo e historial y define prioridad; rechazo o falta de requisitos impiden asignar. |
| TS08 | Cuadrillas, cuentas e integrantes | Solo cuentas activas con rol cuadrilla se ofrecen para vincular; una pertenencia finalizada deja de autorizar sus tareas. |
| TS09 | Disponibilidad y reasignación | Recursos ocupados, de baja o no operativos se rechazan con 409; una reasignación válida conserva el historial anterior y la nueva asignación. |
| TS10 | Ejecución y resolución | Cuadrilla autorizada inicia y después finaliza. Esto deja pendiente la validación municipal; el administrador resuelve solo con todas las atenciones finalizadas. |
| TS11 | Reapertura y duplicidad | Reapertura solo de resueltos; duplicidad conserva ambos reportes y rechaza ciclos o referencia al propio reporte. |
| TS12 | Catálogos e indicadores | Las opciones activas y los filtros reflejan los datos; los estados fijos no se alteran y una capacidad de vehículo no se interpreta como toneladas recogidas. |
| TS13 | CRUD de Persona y función SQL | Administrador crea, lista, consulta mediante obtener_persona, actualiza y borra solo un registro de prueba sin vínculos; ausente devuelve 404 y vínculos impiden borrar con 409. |
| TS14 | Integraciones no disponibles | Fallo o ausencia de clave de DNI/geocodificación muestra explicación y conserva captura manual; fallo de teselas conserva referencia y coordenadas. |
| TS15 | Interfaz adaptable y teclado | Formularios de registro, reporte y gestión utilizables a 360, 768 y 1366 píxeles; botones, etiquetas y foco accesibles y errores legibles. |
| TS16 | Origen y atomicidad | Origen no autorizado devuelve 403; un fallo al guardar historial revierte la operación asociada. La prueba de fallo usa dobles de prueba o una base aislada, sin inducir fallos en producción. |

Los casos son criterios que se traducirán en el plan de TestSprite y en las
pruebas existentes; no se declara que una sola suite cubra toda la matriz.
La atomicidad y la concurrencia requieren comprobaciones de backend pertinentes,
no únicamente clics en la interfaz. Las primeras ejecuciones deben ser funcionales,
sin pruebas de carga ni consumo masivo de proveedores.

### Interpretación de respuestas y dependencias

- 401: sesión ausente/expirada o credenciales incorrectas; puede ser un resultado
  correcto de una prueba negativa, no un fallo del producto.
- 403: rol, propiedad, pertenencia u origen no autorizado.
- 404: registro/foto inexistente o consulta de DNI sin resultados según el caso.
- 409: duplicidad de datos, recurso ocupado o transición incompatible.
- 422: entrada inválida o restricción de integridad que rechaza la operación.
- 429: límite de solicitudes. Actualmente registro, login y consulta DNI limitan
  a 10, 15 y 20 intentos, respectivamente, por clave de IP en ventanas de 600
  segundos; geocodificación limita a 60 por usuario. Planificar la suite para
  respetarlos; no desactivar los límites del servicio publicado.
- 503: base o proveedor no disponible; es aceptable solo cuando el caso provoca
  expresamente esa ausencia y comprueba la alternativa esperada. No aceptar un
  503 inesperado en un flujo que requiere la base operativa.
- 502/timeout: revisar proxy, direcciones, túnel y disponibilidad antes de atribuir
  el error al formulario. El arranque en frío de Render no es una medida del
  rendimiento estable de la aplicación local.

## 17. Evidencias y finalización

Antes de ejecutar se revisan el PRD normalizado, los casos generados, las URL y
los roles utilizados. Después se registra el entorno, versión del código,
identificadores de casos, resultados y evidencia de cada fallo. Si TestSprite
genera archivos en `testsprite_tests/`, revisar su contenido antes del commit y
excluir credenciales, configuración temporal, cookies, fotos y datos personales.

Las pruebas Pytest y Vitest existentes se mantienen; TestSprite las complementa.
Su ejecución no habilita automáticamente cambios de código o correcciones
generadas. Los fallos se reproducen y se corrigen en la rama de trabajo, se
repiten los casos afectados y se documentan los que quedaron bloqueados por
entorno o proveedor. No inventar porcentajes de cobertura ni resultados aprobados.

La publicación continúa con commit, push, pull request, comprobaciones de CI,
revisión y fusión. No configurar una ejecución automática sobre la base publicada
ni desplegar correcciones como consecuencia de actualizar este documento.
