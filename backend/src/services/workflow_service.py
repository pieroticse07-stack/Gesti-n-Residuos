"""Reglas y coordinación del flujo municipal; sin consultas SQL.

Cada operación conserva una única transacción para los cambios y sus historiales.
"""
from fastapi import HTTPException
from backend.repositories.workflow_repository import CATALOGS, WorkflowRepository
from backend.services.report_photo import prepare_photo


def require(condition, message, status=409):
    if not condition:
        raise HTTPException(status, message)


class WorkflowService:
    def __init__(self, repository: WorkflowRepository):
        self.repository = repository

    def _one(self, conn, table, key, identifier):
        row = self.repository.get_for_update(conn, table, key, identifier)
        require(row is not None, 'No se encontró el registro.', 404)
        return row

    def catalogs(self, include_inactive=False):
        return self.repository.catalogs(include_inactive)

    def save_catalog(self, kind, data, identifier=None):
        require(kind in CATALOGS, 'Catálogo desconocido.', 404)
        table, key, label = CATALOGS[kind]
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            if kind == 'estados':
                require(identifier is not None, 'Los estados del flujo ya están definidos.')
                old = self._one(conn, table, key, identifier)
                require(data['nombre'] == old[label] and data['activo'], 'Los estados pendiente, en proceso y resuelto deben conservar su nombre y permanecer activos.')
                return old
            fields = {label: data['nombre'], 'activo': data['activo']}
            if kind == 'tipos':
                fields['descripcion'] = data['descripcion']
            if kind == 'prioridades':
                fields['orden'] = data['orden']
            if identifier:
                self._one(conn, table, key, identifier)
                return self.repository.update_catalog(conn, identifier, table, key, fields)
            return self.repository.insert_catalog(conn, table, fields)

    def reports(self, user):
        owner_id = user['idUsuario'] if user['rol'] == 'ciudadano' else None
        crew_user_id = user['idUsuario'] if user['rol'] == 'cuadrilla' else None
        return self.repository.reports(owner_id=owner_id, crew_user_id=crew_user_id)

    def can_read(self, conn, report_id, user):
        row = self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', report_id)
        if user['rol'] == 'ciudadano':
            require(row['idUsuarioReportante'] == user['idUsuario'], 'No tienes acceso a este reporte.', 403)
        if user['rol'] == 'cuadrilla':
            found = self.repository.find_report_membership(conn, report_id, user)
            require(found, 'No tienes acceso a este reporte.', 403)
        return row

    def detail(self, identifier, user):
        with self.repository.transaction() as conn:
            self.can_read(conn, identifier, user)
            row = self.repository.get_report_detail(conn, identifier)
            row['fotoDisponible'] = self.repository.find_photo(conn, identifier) is not None
            history = self.repository.state_history(conn, identifier)
            reviews = self.repository.review_history(conn, identifier)
            result = {'reporte': row, 'estados': history, 'revisiones': reviews, 'atenciones': self._attentions(conn, identifier, user)}
            if user['rol'] == 'administrador':
                result['prioridades'] = self.repository.priority_history(conn, identifier)
                result['asignaciones'] = self.repository.assignment_history(conn, identifier)
            return result

    def change_state(self, conn, report_id, name, user_id, note):
        state = self.repository.find_active_state(conn, name)
        require(state, 'El estado requerido no está disponible.')
        self.repository.update_report_state(conn, report_id, state)
        self.repository.insert_state_history(conn, report_id, user_id, note, state)

    def create_report(self, data, user):
        photo = prepare_photo(data.get('imagenBase64'))
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            catalog = self._one(conn, 'TIPO_RESIDUO', 'idTipoResiduo', data['idTipoResiduo'])
            require(catalog['activo'], 'Elige un tipo de residuo activo.')
            state = self.repository.find_pending_state(conn)
            require(state, 'El estado pendiente no está disponible.')
            row = self.repository.insert_report(conn, user, data, state)
            self.change_state(conn, row['idReporte'], 'pendiente', user['idUsuario'], 'Reporte recibido. Pendiente de revisión municipal.')
            if photo:
                self.repository.insert_photo(conn, photo, row)
            return row

    def report_photo(self, identifier, user):
        with self.repository.transaction() as conn:
            self.can_read(conn, identifier, user)
            row = self.repository.get_photo(conn, identifier)
            require(row, 'Este reporte no tiene fotografía.', 404)
            return row

    def review(self, identifier, data, user):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', identifier)
            count = self.repository.find_report_attention(conn, identifier)
            require(not count, 'No se puede cambiar la revisión de un reporte con atenciones registradas.')
            require(data['revision'] != 'aprobado' or data['validacionTerritorial'] == 'dentro', 'Solo se aprueban reportes dentro del ámbito municipal.')
            self.repository.update_review(conn, identifier, data, user)
            self.repository.insert_review_history(conn, identifier, data, user)
            return {'message': 'Decisión municipal guardada.'}

    def priority(self, identifier, data, user):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', identifier)
            p = self._one(conn, 'PRIORIDAD', 'idPrioridad', data['idPrioridad'])
            require(p['activo'], 'La prioridad está desactivada.')
            self.repository.update_priority(conn, identifier, data)
            self.repository.insert_priority_history(conn, identifier, data, user)
            return {'message': 'Prioridad registrada con su historial.'}

    def duplicate(self, identifier, data, user):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            r = self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', identifier)
            current = data['idReporteOriginal']
            seen = {identifier}
            while current is not None:
                require(current not in seen, 'No se permiten duplicados de sí mismos ni relaciones circulares.')
                seen.add(current)
                current = self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', current)['idReporteOriginal']
            self.repository.update_duplicate(conn, identifier, data)
            state = self.repository.get_duplicate_state(conn, r)
            self.change_state(conn, identifier, state['nombreEstado'], user['idUsuario'], 'Revisión de duplicidad: ' + data['motivo'])
            return {'message': 'Relación de duplicidad guardada sin eliminar reportes.'}

    def resources(self):
        return self.repository.resources()

    def save_resource(self, kind, data, identifier=None):
        table, key = ('CUADRILLA', 'idCuadrilla') if kind == 'cuadrillas' else ('VEHICULO_RECOLECTOR', 'idVehiculo')
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            if identifier:
                self._one(conn, table, key, identifier)
                if not data['activo'] or data.get('estadoOperativo', 'operativo') != 'operativo':
                    active = self.repository.find_resource_attention(conn, identifier, key)
                    require(not active, 'Reasigna o finaliza la atención antes de dar de baja o retirar el recurso.')
            fields = {k: v for k, v in data.items() if k != 'activo'}
            if 'placa' in fields:
                fields['placa'] = fields['placa'].upper()
            if identifier:
                return self.repository.update_resource(conn, identifier, table, key, data, fields)
            require(data['activo'], 'Un recurso nuevo debe estar activo.')
            return self.repository.insert_resource(conn, table, fields)

    def membership(self, crew_id, user_id):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            c = self._one(conn, 'CUADRILLA', 'idCuadrilla', crew_id)
            require(c['fechaBaja'] is None, 'La cuadrilla está de baja.')
            u = self.repository.find_active_crew_user(conn, user_id)
            require(u, 'Selecciona una cuenta activa con rol cuadrilla.')
            return self.repository.insert_membership(conn, user_id, crew_id)

    def end_membership(self, identifier):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            self._one(conn, 'PERTENENCIA_CUADRILLA', 'idPertenencia', identifier)
            self.repository.finish_membership(conn, identifier)
            return {'message': 'Pertenencia finalizada.'}

    def _check_resources(self, conn, data, except_id=None):
        c = self._one(conn, 'CUADRILLA', 'idCuadrilla', data['idCuadrilla'])
        v = self._one(conn, 'VEHICULO_RECOLECTOR', 'idVehiculo', data['idVehiculo'])
        require(c['fechaBaja'] is None, 'La cuadrilla está de baja.')
        require(v['fechaBaja'] is None and v['estadoOperativo'] == 'operativo', 'El vehículo no está operativo.')
        busy = self.repository.find_busy_resource(conn, except_id, data)
        require(not busy, 'La cuadrilla o el vehículo ya tiene una atención abierta. Elige recursos disponibles.')

    def assign(self, report_id, data, user, attention_id=None):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            r = self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', report_id)
            require(r['revision'] == 'aprobado' and r['validacionTerritorial'] == 'dentro' and r['idPrioridad'], 'Primero aprueba el reporte, valida su ámbito y establece una prioridad.')
            state = self.repository.get_assignment_state(conn, r)
            require(state['nombreEstado'] != 'resuelto', 'Reabre el reporte antes de asignar otra atención.')
            self._check_resources(conn, data, attention_id)
            if attention_id:
                a = self._one(conn, 'ATENCION_LIMPIEZA', 'idAtencion', attention_id)
                require(a['idReporte'] == report_id and a['fechaInicio'] is None and (a['fechaFin'] is None), 'Solo se reasignan atenciones que todavía no han comenzado.')
                self.repository.finish_previous_assignment(conn, attention_id)
                self.repository.update_assignment(conn, attention_id, data, user)
            else:
                a = self.repository.insert_attention(conn, report_id, data, user)
                attention_id = a['idAtencion']
            self.repository.insert_assignment_history(conn, attention_id, data, user)
            return {'message': 'Asignación guardada.', 'idAtencion': attention_id}

    def _attentions(self, conn, report_id=None, user=None):
        crew_user_id = user['idUsuario'] if user and user['rol'] == 'cuadrilla' else None
        return self.repository.report_attentions(conn, report_id, crew_user_id)

    def attentions(self, user):
        crew_user_id = user['idUsuario'] if user['rol'] == 'cuadrilla' else None
        return self.repository.attentions(crew_user_id=crew_user_id)

    def attention_action(self, identifier, action, note, user):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            a = self._one(conn, 'ATENCION_LIMPIEZA', 'idAtencion', identifier)
            if user['rol'] == 'cuadrilla':
                member = self.repository.find_attention_membership(conn, a, user)
                require(member, 'No puedes modificar tareas fuera de tu pertenencia vigente.', 403)
            require(a['fechaFin'] is None, 'La atención ya finalizó.')
            if action == 'iniciar':
                require(a['fechaInicio'] is None, 'La atención ya comenzó.')
                self.repository.start_attention(conn, identifier)
                self.change_state(conn, a['idReporte'], 'en proceso', user['idUsuario'], 'La cuadrilla inició la atención.')
            elif action == 'finalizar':
                require(a['fechaInicio'] is not None, 'Primero registra el inicio de la atención.')
                self.repository.finish_attention(conn, note, identifier)
                self.repository.finish_assignment_history(conn, identifier)
                self.change_state(conn, a['idReporte'], 'en proceso', user['idUsuario'], 'Intervención finalizada. Pendiente de validación municipal: ' + note)
            else:
                self.repository.append_attention_note(conn, note, identifier)
                state = self.repository.get_attention_report_state(conn, a)
                self.change_state(conn, a['idReporte'], state['nombreEstado'], user['idUsuario'], 'Observación de cuadrilla: ' + note)
            return {'message': 'Avance registrado con su historial.'}

    def close(self, identifier, note, user, reopen=False):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            r = self._one(conn, 'REPORTE_INCIDENCIA', 'idReporte', identifier)
            require(r['revision'] == 'aprobado', 'Solo se atienden reportes aprobados.')
            state = self.repository.get_closure_state(conn, r)
            if reopen:
                require(state['nombreEstado'] == 'resuelto', 'Solo se reabren reportes resueltos.')
            else:
                require(state['nombreEstado'] != 'resuelto', 'El reporte ya está resuelto.')
                rows = self.repository.attention_end_dates(conn, identifier)
                require(rows and all((a['fechaFin'] for a in rows)), 'Debes finalizar todas las atenciones antes de resolver el reporte.')
            self.change_state(conn, identifier, 'pendiente' if reopen else 'resuelto', user['idUsuario'], ('Reapertura: ' if reopen else 'Resolución validada: ') + note)
            return {'message': 'Reporte reabierto.' if reopen else 'Resolución confirmada.'}

    def accounts(self):
        return self.repository.accounts()

    def save_account(self, identifier, data, user):
        with self.repository.transaction() as conn:
            self.repository.lock(conn)
            self._one(conn, 'USUARIO_SISTEMA', 'idUsuario', identifier)
            require(identifier != user['idUsuario'], 'No puedes cambiar tu propio rol ni desactivar tu sesión administrativa.')
            active = self.repository.find_current_membership(conn, identifier)
            require(not active or (data['activo'] and data['rol'] == 'cuadrilla'), 'Finaliza su pertenencia a las cuadrillas antes de cambiar el rol o desactivar la cuenta.')
            role = self.repository.find_account_role(conn, data)
            require(role, 'Rol no disponible.')
            self.repository.update_account(conn, identifier, role, data)
            self.repository.delete_account_sessions(conn, identifier)
            return {'message': 'Cuenta actualizada y sesiones anteriores revocadas.'}

    def indicators(self, date_from=None, date_to=None):
        return self.repository.indicators(date_from, date_to)
