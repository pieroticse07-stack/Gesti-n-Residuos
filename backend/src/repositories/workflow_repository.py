"""Consultas PostgreSQL del flujo municipal, sin reglas ni errores HTTP."""
from psycopg import sql
from backend.database import connection

REPORT_SELECT = """SELECT r.*,t."nombreTipo",p."nombrePrioridad",p.orden,
 e."nombreEstado",concat(per.nombres,' ',per.apellidos) AS reportante
 FROM public."REPORTE_INCIDENCIA" r
 JOIN public."TIPO_RESIDUO" t ON t."idTipoResiduo"=r."idTipoResiduo"
 JOIN public."ESTADO_REPORTE" e ON e."idEstadoReporte"=r."idEstadoReporte"
 LEFT JOIN public."PRIORIDAD" p ON p."idPrioridad"=r."idPrioridad"
 JOIN public."USUARIO_SISTEMA" u ON u."idUsuario"=r."idUsuarioReportante"
 JOIN public."Persona" per ON per."idPersona"=u."idPersona\""""

CATALOGS = {'tipos': ('TIPO_RESIDUO', 'idTipoResiduo', 'nombreTipo'), 'prioridades': ('PRIORIDAD', 'idPrioridad', 'nombrePrioridad'), 'estados': ('ESTADO_REPORTE', 'idEstadoReporte', 'nombreEstado')}


class WorkflowRepository:
    def transaction(self):
        """La conexión confirma al terminar y revierte si el servicio falla."""
        return connection()

    def lock(self, conn):
        # Conservar la exclusión mutua entre asignaciones y transiciones.
        conn.execute('SELECT pg_advisory_xact_lock(728401)')

    def get_for_update(self, conn, table, key, identifier):
        return conn.execute(
            sql.SQL('SELECT * FROM public.{} WHERE {}=%s FOR UPDATE').format(
                sql.Identifier(table), sql.Identifier(key)), (identifier,)
        ).fetchone()

    def catalogs(self, include_inactive=False):
        with connection() as conn:
            result = {}
            for name, (table, key, label) in CATALOGS.items():
                result[name] = conn.execute(sql.SQL('SELECT * FROM public.{} {} ORDER BY {}').format(sql.Identifier(table), sql.SQL('' if include_inactive else 'WHERE activo'), sql.Identifier('orden' if name == 'prioridades' else key))).fetchall()
            return result

    def reports(self, owner_id=None, crew_user_id=None):
        with connection() as conn:
            if owner_id is not None:
                clause = ' WHERE r."idUsuarioReportante"=%s'
                params = (owner_id,)
            elif crew_user_id is not None:
                clause = """ WHERE EXISTS (SELECT 1 FROM public."ATENCION_LIMPIEZA" a JOIN public."PERTENENCIA_CUADRILLA" m ON m."idCuadrilla"=a."idCuadrilla"
                WHERE a."idReporte"=r."idReporte" AND m."idUsuario"=%s AND m."fechaInicio"<=now() AND (m."fechaFin" IS NULL OR m."fechaFin">now()))"""
                params = (crew_user_id,)
            else:
                clause = ''
                params = ()
            return conn.execute(REPORT_SELECT + clause + ' ORDER BY r."fechaReporte" DESC LIMIT 1000', params).fetchall()

    def resources(self):
        with connection() as conn:
            crews = conn.execute('SELECT c.*, NOT EXISTS(SELECT 1 FROM public."ATENCION_LIMPIEZA" a WHERE a."idCuadrilla"=c."idCuadrilla" AND a."fechaFin" IS NULL) AND c."fechaBaja" IS NULL AS disponible FROM public."CUADRILLA" c ORDER BY c."idCuadrilla"').fetchall()
            vehicles = conn.execute('SELECT v.*,NOT EXISTS(SELECT 1 FROM public."ATENCION_LIMPIEZA" a WHERE a."idVehiculo"=v."idVehiculo" AND a."fechaFin" IS NULL) AND v."fechaBaja" IS NULL AND v."estadoOperativo"=\'operativo\' AS disponible FROM public."VEHICULO_RECOLECTOR" v ORDER BY v."idVehiculo"').fetchall()
            members = conn.execute('SELECT m.*,concat(p.nombres,\' \',p.apellidos) AS integrante FROM public."PERTENENCIA_CUADRILLA" m JOIN public."USUARIO_SISTEMA" u ON u."idUsuario"=m."idUsuario" JOIN public."Persona" p ON p."idPersona"=u."idPersona" ORDER BY m."idPertenencia"').fetchall()
            return {'cuadrillas': crews, 'vehiculos': vehicles, 'integrantes': members}

    def report_attentions(self, conn, report_id=None, crew_user_id=None):
        clause = ''
        params = ()
        if report_id:
            clause = 'WHERE a."idReporte"=%s'
            params = (report_id,)
        if crew_user_id is not None:
            clause += (' AND ' if clause else 'WHERE ') + 'EXISTS (SELECT 1 FROM public."PERTENENCIA_CUADRILLA" m WHERE m."idCuadrilla"=a."idCuadrilla" AND m."idUsuario"=%s AND m."fechaInicio"<=now() AND (m."fechaFin" IS NULL OR m."fechaFin">now()))'
            params += (crew_user_id,)
        return conn.execute("""SELECT a.*,c."nombreCuadrilla",v.placa,r.descripcion,r."direccionReferencia",r.latitud,r.longitud,p."nombrePrioridad" FROM public."ATENCION_LIMPIEZA" a
        JOIN public."CUADRILLA" c ON c."idCuadrilla"=a."idCuadrilla" JOIN public."VEHICULO_RECOLECTOR" v ON v."idVehiculo"=a."idVehiculo"
        JOIN public."REPORTE_INCIDENCIA" r ON r."idReporte"=a."idReporte" LEFT JOIN public."PRIORIDAD" p ON p."idPrioridad"=r."idPrioridad" """ + clause + ' ORDER BY a."idAtencion" DESC', params).fetchall()

    def attentions(self, crew_user_id=None):
        with connection() as conn:
            return self.report_attentions(conn, crew_user_id=crew_user_id)

    def accounts(self):
        with connection() as conn:
            return conn.execute('SELECT u."idUsuario",u.correo,u."idPersona",r."nombreRol" AS rol,u."fechaEliminacion",concat(p.nombres,\' \',p.apellidos) AS nombre FROM public."USUARIO_SISTEMA" u JOIN public."ROL" r ON r."idRol"=u."idRol" JOIN public."Persona" p ON p."idPersona"=u."idPersona" ORDER BY u."idUsuario"').fetchall()

    def indicators(self, date_from=None, date_to=None):
        with connection() as conn:
            params = (date_from, date_from, date_to, date_to)
            counts = conn.execute("""SELECT count(*) AS total,count(*) FILTER(WHERE r.revision='pendiente') AS revision_pendiente,
            count(*) FILTER(WHERE r.revision='aprobado') AS aprobados,count(*) FILTER(WHERE r.revision='rechazado') AS rechazados,
            count(*) FILTER(WHERE r.revision='aprobado' AND e."nombreEstado"='pendiente') AS pendientes,
            count(*) FILTER(WHERE r.revision='aprobado' AND e."nombreEstado"='en proceso') AS en_proceso,
            count(*) FILTER(WHERE r.revision='aprobado' AND e."nombreEstado"='resuelto') AS resueltos
            FROM public."REPORTE_INCIDENCIA" r JOIN public."ESTADO_REPORTE" e ON e."idEstadoReporte"=r."idEstadoReporte"
            WHERE (%s::date IS NULL OR r."fechaReporte">=%s::date) AND (%s::date IS NULL OR r."fechaReporte"<%s::date+interval '1 day')""", params).fetchone()
            load = conn.execute("""SELECT c."nombreCuadrilla",count(a."idAtencion") AS total,count(a."idAtencion") FILTER(WHERE a."fechaFin" IS NULL) AS abiertas
            FROM public."CUADRILLA" c LEFT JOIN (public."ATENCION_LIMPIEZA" a JOIN public."REPORTE_INCIDENCIA" r ON r."idReporte"=a."idReporte"
            AND (%s::date IS NULL OR r."fechaReporte">=%s::date) AND (%s::date IS NULL OR r."fechaReporte"<%s::date+interval '1 day')) ON a."idCuadrilla"=c."idCuadrilla" GROUP BY c."idCuadrilla" ORDER BY total DESC""", params).fetchall()
            times = conn.execute("""WITH tiempos AS (SELECT r."idReporte",r."fechaReporte",e."nombreEstado",
            (SELECT min(a."fechaInicio") FROM public."ATENCION_LIMPIEZA" a WHERE a."idReporte"=r."idReporte") AS inicio,
            (SELECT max(h."fechaCambio") FROM public."HISTORIAL_ESTADO_REPORTE" h JOIN public."ESTADO_REPORTE" s ON s."idEstadoReporte"=h."idEstadoReporte" WHERE h."idReporte"=r."idReporte" AND s."nombreEstado"='resuelto') AS cierre
            FROM public."REPORTE_INCIDENCIA" r JOIN public."ESTADO_REPORTE" e ON e."idEstadoReporte"=r."idEstadoReporte" WHERE r.revision='aprobado'
            AND (%s::date IS NULL OR r."fechaReporte">=%s::date) AND (%s::date IS NULL OR r."fechaReporte"<%s::date+interval '1 day'))
            SELECT avg(extract(epoch FROM inicio-"fechaReporte")/3600) AS horas_inicio,
            avg(extract(epoch FROM cierre-"fechaReporte")/3600) FILTER(WHERE "nombreEstado"='resuelto') AS horas_resolucion FROM tiempos""", params).fetchone()
            return {**counts, **times, 'cuadrillas': load, 'actualizado': conn.execute('SELECT now() AS fecha').fetchone()['fecha'], 'desde': date_from, 'hasta': date_to}

    def update_catalog(self, conn, identifier, table, key, fields):
        return conn.execute(sql.SQL('UPDATE public.{} SET {} WHERE {}=%s RETURNING *').format(sql.Identifier(table), sql.SQL(',').join((sql.SQL('{}=%s').format(sql.Identifier(k)) for k in fields)), sql.Identifier(key)), (*fields.values(), identifier)).fetchone()

    def insert_catalog(self, conn, table, fields):
        return conn.execute(sql.SQL('INSERT INTO public.{} ({}) VALUES ({}) RETURNING *').format(sql.Identifier(table), sql.SQL(',').join(map(sql.Identifier, fields)), sql.SQL(',').join((sql.Placeholder() for _ in fields))), tuple(fields.values())).fetchone()

    def find_report_membership(self, conn, report_id, user):
        return conn.execute("""SELECT 1 FROM public."ATENCION_LIMPIEZA" a JOIN public."PERTENENCIA_CUADRILLA" m ON m."idCuadrilla"=a."idCuadrilla"
            WHERE a."idReporte"=%s AND m."idUsuario"=%s AND m."fechaInicio"<=now() AND (m."fechaFin" IS NULL OR m."fechaFin">now())""", (report_id, user['idUsuario'])).fetchone()

    def get_report_detail(self, conn, identifier):
        return conn.execute(REPORT_SELECT + ' WHERE r."idReporte"=%s', (identifier,)).fetchone()

    def find_photo(self, conn, identifier):
        return conn.execute('SELECT 1 FROM public."FOTO_REPORTE" WHERE "idReporte"=%s', (identifier,)).fetchone()

    def state_history(self, conn, identifier):
        return conn.execute("""SELECT h.*,e."nombreEstado",concat(p.nombres,' ',p.apellidos) AS responsable FROM public."HISTORIAL_ESTADO_REPORTE" h
            JOIN public."ESTADO_REPORTE" e ON e."idEstadoReporte"=h."idEstadoReporte"
            JOIN public."USUARIO_SISTEMA" u ON u."idUsuario"=h."idUsuarioResponsable" JOIN public."Persona" p ON p."idPersona"=u."idPersona"
            WHERE h."idReporte"=%s ORDER BY h."fechaCambio",h."idHistorial\"""", (identifier,)).fetchall()

    def review_history(self, conn, identifier):
        return conn.execute('SELECT revision,motivo,"fechaCambio" FROM public."HISTORIAL_REVISION_REPORTE" WHERE "idReporte"=%s ORDER BY "idRevision"', (identifier,)).fetchall()

    def priority_history(self, conn, identifier):
        return conn.execute('SELECT h.*,p."nombrePrioridad" FROM public."HISTORIAL_PRIORIDAD" h JOIN public."PRIORIDAD" p ON p."idPrioridad"=h."idPrioridad" WHERE h."idReporte"=%s ORDER BY h."idHistorialPrioridad"', (identifier,)).fetchall()

    def assignment_history(self, conn, identifier):
        return conn.execute("""SELECT h.*,c."nombreCuadrilla",v.placa FROM public."HISTORIAL_ASIGNACION" h
                JOIN public."ATENCION_LIMPIEZA" a ON a."idAtencion"=h."idAtencion" JOIN public."CUADRILLA" c ON c."idCuadrilla"=h."idCuadrilla"
                JOIN public."VEHICULO_RECOLECTOR" v ON v."idVehiculo"=h."idVehiculo" WHERE a."idReporte"=%s ORDER BY h."idHistorialAsignacion\"""", (identifier,)).fetchall()

    def find_active_state(self, conn, name):
        return conn.execute('SELECT "idEstadoReporte" FROM public."ESTADO_REPORTE" WHERE "nombreEstado"=%s AND activo', (name,)).fetchone()

    def update_report_state(self, conn, report_id, state):
        return conn.execute('UPDATE public."REPORTE_INCIDENCIA" SET "idEstadoReporte"=%s WHERE "idReporte"=%s', (state['idEstadoReporte'], report_id))

    def insert_state_history(self, conn, report_id, user_id, note, state):
        return conn.execute('INSERT INTO public."HISTORIAL_ESTADO_REPORTE" ("idReporte","idEstadoReporte","idUsuarioResponsable",observacion) VALUES (%s,%s,%s,%s)', (report_id, state['idEstadoReporte'], user_id, note))

    def find_pending_state(self, conn):
        return conn.execute('SELECT "idEstadoReporte" FROM public."ESTADO_REPORTE" WHERE "nombreEstado"=\'pendiente\' AND activo').fetchone()

    def insert_report(self, conn, user, data, state):
        return conn.execute("""INSERT INTO public."REPORTE_INCIDENCIA" ("idUsuarioReportante","idTipoResiduo","idEstadoReporte",descripcion,"direccionReferencia",latitud,longitud)
            VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING *""", (user['idUsuario'], data['idTipoResiduo'], state['idEstadoReporte'], data['descripcion'], data['direccionReferencia'], data['latitud'], data['longitud'])).fetchone()

    def insert_photo(self, conn, photo, row):
        return conn.execute('INSERT INTO public."FOTO_REPORTE" ("idReporte",contenido) VALUES (%s,%s)', (row['idReporte'], photo))

    def get_photo(self, conn, identifier):
        return conn.execute('SELECT contenido,"tipoContenido" FROM public."FOTO_REPORTE" WHERE "idReporte"=%s', (identifier,)).fetchone()

    def find_report_attention(self, conn, identifier):
        return conn.execute('SELECT 1 FROM public."ATENCION_LIMPIEZA" WHERE "idReporte"=%s LIMIT 1', (identifier,)).fetchone()

    def update_review(self, conn, identifier, data, user):
        return conn.execute('UPDATE public."REPORTE_INCIDENCIA" SET revision=%s,"validacionTerritorial"=%s,"idUsuarioValidador"=%s,"fechaValidacion"=now(),"observacionValidacion"=%s WHERE "idReporte"=%s', (data['revision'], data['validacionTerritorial'], user['idUsuario'], data['motivo'], identifier))

    def insert_review_history(self, conn, identifier, data, user):
        return conn.execute('INSERT INTO public."HISTORIAL_REVISION_REPORTE" ("idReporte",revision,"idUsuarioResponsable",motivo) VALUES (%s,%s,%s,%s)', (identifier, data['revision'], user['idUsuario'], data['motivo']))

    def update_priority(self, conn, identifier, data):
        return conn.execute('UPDATE public."REPORTE_INCIDENCIA" SET "idPrioridad"=%s WHERE "idReporte"=%s', (data['idPrioridad'], identifier))

    def insert_priority_history(self, conn, identifier, data, user):
        return conn.execute('INSERT INTO public."HISTORIAL_PRIORIDAD" ("idReporte","idPrioridad","idUsuarioResponsable",motivo) VALUES (%s,%s,%s,%s)', (identifier, data['idPrioridad'], user['idUsuario'], data['motivo']))

    def update_duplicate(self, conn, identifier, data):
        return conn.execute('UPDATE public."REPORTE_INCIDENCIA" SET "idReporteOriginal"=%s WHERE "idReporte"=%s', (data['idReporteOriginal'], identifier))

    def get_duplicate_state(self, conn, r):
        return conn.execute('SELECT "nombreEstado" FROM public."ESTADO_REPORTE" WHERE "idEstadoReporte"=%s', (r['idEstadoReporte'],)).fetchone()

    def find_resource_attention(self, conn, identifier, key):
        return conn.execute(sql.SQL('SELECT 1 FROM public."ATENCION_LIMPIEZA" WHERE {}=%s AND "fechaFin" IS NULL').format(sql.Identifier(key)), (identifier,)).fetchone()

    def update_resource(self, conn, identifier, table, key, data, fields):
        sets = [sql.SQL('{}=%s').format(sql.Identifier(k)) for k in fields]
        sets.append(sql.SQL('"fechaBaja"=CASE WHEN %s THEN NULL ELSE COALESCE("fechaBaja",now()) END'))
        return conn.execute(sql.SQL('UPDATE public.{} SET {} WHERE {}=%s RETURNING *').format(sql.Identifier(table), sql.SQL(',').join(sets), sql.Identifier(key)), (*fields.values(), data['activo'], identifier)).fetchone()

    def insert_resource(self, conn, table, fields):
        return conn.execute(sql.SQL('INSERT INTO public.{} ({}) VALUES ({}) RETURNING *').format(sql.Identifier(table), sql.SQL(',').join(map(sql.Identifier, fields)), sql.SQL(',').join((sql.Placeholder() for _ in fields))), tuple(fields.values())).fetchone()

    def find_active_crew_user(self, conn, user_id):
        return conn.execute('SELECT u.* FROM public."USUARIO_SISTEMA" u JOIN public."ROL" r ON r."idRol"=u."idRol" WHERE u."idUsuario"=%s AND u."fechaEliminacion" IS NULL AND r."nombreRol"=\'cuadrilla\' ', (user_id,)).fetchone()

    def insert_membership(self, conn, user_id, crew_id):
        return conn.execute('INSERT INTO public."PERTENENCIA_CUADRILLA" ("idUsuario","idCuadrilla") VALUES (%s,%s) RETURNING *', (user_id, crew_id)).fetchone()

    def finish_membership(self, conn, identifier):
        return conn.execute('UPDATE public."PERTENENCIA_CUADRILLA" SET "fechaFin"=COALESCE("fechaFin",now()) WHERE "idPertenencia"=%s', (identifier,))

    def find_busy_resource(self, conn, except_id, data):
        return conn.execute('SELECT 1 FROM public."ATENCION_LIMPIEZA" WHERE "fechaFin" IS NULL AND ("idCuadrilla"=%s OR "idVehiculo"=%s) AND (%s::bigint IS NULL OR "idAtencion"<>%s)', (data['idCuadrilla'], data['idVehiculo'], except_id, except_id)).fetchone()

    def get_assignment_state(self, conn, r):
        return conn.execute('SELECT "nombreEstado" FROM public."ESTADO_REPORTE" WHERE "idEstadoReporte"=%s', (r['idEstadoReporte'],)).fetchone()

    def finish_previous_assignment(self, conn, attention_id):
        return conn.execute('UPDATE public."HISTORIAL_ASIGNACION" SET "fechaFin"=now() WHERE "idAtencion"=%s AND "fechaFin" IS NULL', (attention_id,))

    def update_assignment(self, conn, attention_id, data, user):
        return conn.execute('UPDATE public."ATENCION_LIMPIEZA" SET "idCuadrilla"=%s,"idVehiculo"=%s,"idUsuarioAsignador"=%s,"fechaAsignacion"=now() WHERE "idAtencion"=%s', (data['idCuadrilla'], data['idVehiculo'], user['idUsuario'], attention_id))

    def insert_attention(self, conn, report_id, data, user):
        return conn.execute('INSERT INTO public."ATENCION_LIMPIEZA" ("idReporte","idCuadrilla","idVehiculo","idUsuarioAsignador") VALUES (%s,%s,%s,%s) RETURNING *', (report_id, data['idCuadrilla'], data['idVehiculo'], user['idUsuario'])).fetchone()

    def insert_assignment_history(self, conn, attention_id, data, user):
        return conn.execute('INSERT INTO public."HISTORIAL_ASIGNACION" ("idAtencion","idCuadrilla","idVehiculo","idUsuarioAsignador",motivo) VALUES (%s,%s,%s,%s,%s)', (attention_id, data['idCuadrilla'], data['idVehiculo'], user['idUsuario'], data['motivo']))

    def find_attention_membership(self, conn, a, user):
        return conn.execute('SELECT 1 FROM public."PERTENENCIA_CUADRILLA" WHERE "idCuadrilla"=%s AND "idUsuario"=%s AND "fechaInicio"<=now() AND ("fechaFin" IS NULL OR "fechaFin">now())', (a['idCuadrilla'], user['idUsuario'])).fetchone()

    def start_attention(self, conn, identifier):
        return conn.execute('UPDATE public."ATENCION_LIMPIEZA" SET "fechaInicio"=now() WHERE "idAtencion"=%s', (identifier,))

    def finish_attention(self, conn, note, identifier):
        return conn.execute('UPDATE public."ATENCION_LIMPIEZA" SET "fechaFin"=now(),"observacionCuadrilla"=%s WHERE "idAtencion"=%s', (note, identifier))

    def finish_assignment_history(self, conn, identifier):
        return conn.execute('UPDATE public."HISTORIAL_ASIGNACION" SET "fechaFin"=now() WHERE "idAtencion"=%s AND "fechaFin" IS NULL', (identifier,))

    def append_attention_note(self, conn, note, identifier):
        return conn.execute('UPDATE public."ATENCION_LIMPIEZA" SET "observacionCuadrilla"=concat_ws(E\'\\n\',NULLIF("observacionCuadrilla",\'\'),%s::text) WHERE "idAtencion"=%s', (note, identifier))

    def get_attention_report_state(self, conn, a):
        return conn.execute('SELECT e."nombreEstado" FROM public."REPORTE_INCIDENCIA" r JOIN public."ESTADO_REPORTE" e ON e."idEstadoReporte"=r."idEstadoReporte" WHERE r."idReporte"=%s', (a['idReporte'],)).fetchone()

    def get_closure_state(self, conn, r):
        return conn.execute('SELECT "nombreEstado" FROM public."ESTADO_REPORTE" WHERE "idEstadoReporte"=%s', (r['idEstadoReporte'],)).fetchone()

    def attention_end_dates(self, conn, identifier):
        return conn.execute('SELECT "fechaFin" FROM public."ATENCION_LIMPIEZA" WHERE "idReporte"=%s', (identifier,)).fetchall()

    def find_current_membership(self, conn, identifier):
        return conn.execute('SELECT 1 FROM public."PERTENENCIA_CUADRILLA" WHERE "idUsuario"=%s AND "fechaFin" IS NULL', (identifier,)).fetchone()

    def find_account_role(self, conn, data):
        return conn.execute('SELECT "idRol" FROM public."ROL" WHERE "nombreRol"=%s AND activo', (data['rol'],)).fetchone()

    def update_account(self, conn, identifier, role, data):
        return conn.execute('UPDATE public."USUARIO_SISTEMA" SET "idRol"=%s,"fechaEliminacion"=CASE WHEN %s THEN NULL ELSE now() END WHERE "idUsuario"=%s', (role['idRol'], data['activo'], identifier))

    def delete_account_sessions(self, conn, identifier):
        return conn.execute('DELETE FROM public."SESION" WHERE "idUsuario"=%s', (identifier,))
