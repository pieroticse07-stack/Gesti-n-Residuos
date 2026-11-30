"""Regresiones de reglas, SQL y atomicidad sin tocar Supabase."""
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from backend.repositories import auth_repository, workflow_repository
from backend.schemas.workflow import Login, Registration
from backend.services import auth
from backend.services.workflow_service import WorkflowService


class ScriptedDatabase:
    """Simula resultados SQL y registra confirmación o reversión de la operación."""

    def __init__(self, results, fail_at=None):
        self.results = iter(results)
        self.fail_at = fail_at
        self.calls = []
        self.committed = False
        self.rolled_back = False
        self.connection_count = 0

    def execute(self, query, params=None):
        statement = query if isinstance(query, str) else query.as_string()
        self.calls.append((statement, params))
        if len(self.calls) == self.fail_at:
            raise RuntimeError('Fallo simulado de persistencia')
        result = next(self.results)
        return SimpleNamespace(fetchone=lambda: result, fetchall=lambda: result)

    @contextmanager
    def connection(self):
        self.connection_count += 1
        try:
            yield self
        except Exception:
            self.rolled_back = True
            raise
        else:
            self.committed = True


@pytest.fixture
def municipal_db(monkeypatch):
    def configure(results, fail_at=None):
        db = ScriptedDatabase(results, fail_at)
        monkeypatch.setattr(workflow_repository, 'connection', db.connection)
        return db, WorkflowService(workflow_repository.WorkflowRepository())
    return configure


@pytest.fixture
def auth_db(monkeypatch):
    def configure(results, fail_at=None):
        db = ScriptedDatabase(results, fail_at)
        monkeypatch.setattr(auth_repository, 'connection', db.connection)
        return db
    return configure


def registration():
    return Registration(correo='prueba@example.test', password='ClaveDePrueba98765',
        persona={'nombres': 'Prueba', 'apellidos': 'Temporal', 'dni': '12345678', 'telefono': '900000000'})


def test_registration_stores_only_password_and_session_hashes_in_one_transaction(auth_db):
    user = {'idUsuario': 2, 'rol': 'ciudadano'}
    db = auth_db([{'idPersona': 1}, {'idUsuario': 2}, None, None, user])
    data = registration()
    token, result = auth.register(data)
    assert result == user
    assert db.connection_count == 1 and db.committed and not db.rolled_back
    assert auth.password_valid(data.password, db.calls[1][1][2])
    assert data.password != db.calls[1][1][2]
    assert db.calls[3][1][0] == auth.token_hash(token)
    assert db.calls[3][1][0] != token


def test_registration_rolls_back_person_and_account_when_session_insert_fails(auth_db):
    db = auth_db([{'idPersona': 1}, {'idUsuario': 2}, None], fail_at=4)
    with pytest.raises(RuntimeError):
        auth.register(registration())
    assert db.connection_count == 1 and db.rolled_back and not db.committed
    assert 'INSERT INTO public."SESION"' in db.calls[-1][0]


@pytest.mark.parametrize('known_account', [False, True])
def test_invalid_credentials_never_create_session(auth_db, known_account):
    row = {'idUsuario': 2, 'password': auth.password_hash('OtraClave98765')} if known_account else None
    db = auth_db([row])
    with pytest.raises(HTTPException) as error:
        auth.login(Login(correo='prueba@example.test', password='ClaveDePrueba98765'))
    assert error.value.status_code == 401
    assert error.value.detail == 'Correo o contraseña incorrectos.'
    assert len(db.calls) == 1 and db.rolled_back


def test_login_and_logout_preserve_opaque_session_contract(auth_db):
    data = Login(correo='prueba@example.test', password='ClaveDePrueba98765')
    user = {'idUsuario': 2, 'rol': 'ciudadano'}
    db = auth_db([{'idUsuario': 2, 'password': auth.password_hash(data.password)}, None, None, user])
    token, result = auth.login(data)
    assert result == user and db.committed
    assert db.calls[2][1][0] == auth.token_hash(token)
    db = auth_db([None])
    auth.logout(token)
    assert db.calls[0][1] == (auth.token_hash(token),)
    assert db.committed


@pytest.mark.parametrize('results,status', [([None], 404), ([{'idPersona': 1}, None], 409)])
def test_staff_requires_existing_person_and_active_role(auth_db, results, status):
    db = auth_db(results)
    with pytest.raises(HTTPException) as error:
        auth.create_staff(SimpleNamespace(idPersona=1, rol='cuadrilla'))
    assert error.value.status_code == status
    assert all('INSERT' not in statement for statement, _ in db.calls)


@pytest.mark.parametrize('token', ['', 'x' * 129])
def test_invalid_session_cookie_is_rejected_before_database(auth_db, token):
    db = auth_db([])
    with pytest.raises(HTTPException) as error:
        auth.current_user(SimpleNamespace(cookies={auth.COOKIE: token}))
    assert error.value.status_code == 401 and not db.calls


def test_expired_session_is_rejected(auth_db):
    db = auth_db([None])
    with pytest.raises(HTTPException) as error:
        auth.current_user(SimpleNamespace(cookies={auth.COOKIE: 'opaque-token'}))
    assert error.value.status_code == 401
    assert db.calls[0][1] == (auth.token_hash('opaque-token'),)
    assert 's.expira>now()' in db.calls[0][0]


def report_data():
    return {'idTipoResiduo': 1, 'descripcion': 'Acumulación de residuos de prueba',
            'direccionReferencia': 'Referencia de prueba', 'latitud': -12.06, 'longitud': -75.2}


def test_report_and_initial_history_share_transaction_and_authenticated_owner(municipal_db):
    db, service = municipal_db([None, {'activo': True}, {'idEstadoReporte': 1},
                               {'idReporte': 8}, {'idEstadoReporte': 1}, None, None])
    assert service.create_report(report_data(), {'idUsuario': 10}) == {'idReporte': 8}
    assert db.connection_count == 1 and db.committed
    assert db.calls[3][1][0] == 10
    assert 'INSERT INTO public."REPORTE_INCIDENCIA"' in db.calls[3][0]
    assert 'INSERT INTO public."HISTORIAL_ESTADO_REPORTE"' in db.calls[-1][0]
    assert db.calls[-1][1][0:3] == (8, 1, 10)


def test_report_is_rolled_back_if_history_fails(municipal_db):
    db, service = municipal_db([None, {'activo': True}, {'idEstadoReporte': 1},
                               {'idReporte': 8}, {'idEstadoReporte': 1}, None], fail_at=7)
    with pytest.raises(RuntimeError):
        service.create_report(report_data(), {'idUsuario': 10})
    assert db.connection_count == 1 and db.rolled_back and not db.committed


def test_missing_record_remains_404_from_service(municipal_db):
    db, service = municipal_db([None])
    with pytest.raises(HTTPException) as error:
        service.detail(8, {'idUsuario': 10, 'rol': 'ciudadano'})
    assert error.value.status_code == 404
    assert len(db.calls) == 1


def test_citizen_cannot_read_other_owners_report(municipal_db):
    db, service = municipal_db([{'idUsuarioReportante': 99}])
    with pytest.raises(HTTPException) as error:
        service.detail(8, {'idUsuario': 10, 'rol': 'ciudadano'})
    assert error.value.status_code == 403 and len(db.calls) == 1


def test_unapproved_report_cannot_be_assigned(municipal_db):
    db, service = municipal_db([None, {'revision': 'pendiente'}])
    with pytest.raises(HTTPException) as error:
        service.assign(8, {'idCuadrilla': 2, 'idVehiculo': 3}, {'idUsuario': 1})
    assert error.value.status_code == 409
    assert len(db.calls) == 2 and db.rolled_back


def test_busy_resources_cannot_be_assigned_twice(municipal_db):
    db, service = municipal_db([None,
        {'revision': 'aprobado', 'validacionTerritorial': 'dentro', 'idPrioridad': 1, 'idEstadoReporte': 1},
        {'nombreEstado': 'pendiente'}, {'fechaBaja': None},
        {'fechaBaja': None, 'estadoOperativo': 'operativo'}, {'busy': 1}])
    with pytest.raises(HTTPException) as error:
        service.assign(8, {'idCuadrilla': 2, 'idVehiculo': 3}, {'idUsuario': 1})
    assert error.value.status_code == 409
    assert 'atención abierta' in error.value.detail
    assert all('INSERT' not in statement for statement, _ in db.calls)


def test_report_cannot_close_before_all_attentions_finish(municipal_db):
    db, service = municipal_db([None, {'revision': 'aprobado', 'idEstadoReporte': 1},
                               {'nombreEstado': 'en proceso'}, [{'fechaFin': None}]])
    with pytest.raises(HTTPException) as error:
        service.close(8, 'Resolución', {'idUsuario': 1})
    assert error.value.status_code == 409
    assert all('UPDATE' not in statement.split(' FOR ')[0] for statement, _ in db.calls)


def test_crew_cannot_update_attention_outside_current_membership(municipal_db):
    db, service = municipal_db([None, {'idCuadrilla': 2}, None])
    with pytest.raises(HTTPException) as error:
        service.attention_action(8, 'iniciar', 'Inicio', {'idUsuario': 10, 'rol': 'cuadrilla'})
    assert error.value.status_code == 403 and len(db.calls) == 3


def test_resource_update_keeps_safe_identifiers_and_deactivation_sql(municipal_db):
    db, service = municipal_db([None, {'idCuadrilla': 2}, None, {'idCuadrilla': 2}])
    service.save_resource('cuadrillas', {'nombreCuadrilla': 'Equipo', 'descripcion': '', 'activo': False}, 2)
    statement, params = db.calls[-1]
    assert 'UPDATE public."CUADRILLA" SET "nombreCuadrilla"=%s' in statement
    assert '"fechaBaja"=CASE WHEN %s THEN NULL ELSE COALESCE("fechaBaja",now()) END' in statement
    assert params == ('Equipo', '', False, 2)
    assert db.committed


def test_assignment_and_history_are_saved_in_one_transaction(municipal_db):
    db, service = municipal_db([None,
        {'revision': 'aprobado', 'validacionTerritorial': 'dentro', 'idPrioridad': 1, 'idEstadoReporte': 1},
        {'nombreEstado': 'pendiente'}, {'fechaBaja': None},
        {'fechaBaja': None, 'estadoOperativo': 'operativo'}, None,
        {'idAtencion': 7}, None])
    data = {'idCuadrilla': 2, 'idVehiculo': 3, 'motivo': 'Asignación revisada'}
    result = service.assign(8, data, {'idUsuario': 1})
    assert result == {'message': 'Asignación guardada.', 'idAtencion': 7}
    assert db.connection_count == 1 and db.committed
    assert db.calls[-2][1] == (8, 2, 3, 1)
    assert db.calls[-1][1] == (7, 2, 3, 1, data['motivo'])


def test_reassignment_rolls_back_if_new_history_cannot_be_saved(municipal_db):
    db, service = municipal_db([None,
        {'revision': 'aprobado', 'validacionTerritorial': 'dentro', 'idPrioridad': 1, 'idEstadoReporte': 1},
        {'nombreEstado': 'pendiente'}, {'fechaBaja': None},
        {'fechaBaja': None, 'estadoOperativo': 'operativo'}, None,
        {'idReporte': 8, 'fechaInicio': None, 'fechaFin': None}, None, None], fail_at=10)
    with pytest.raises(RuntimeError):
        service.assign(8, {'idCuadrilla': 2, 'idVehiculo': 3, 'motivo': 'Reasignación'}, {'idUsuario': 1}, 7)
    assert db.connection_count == 1 and db.rolled_back and not db.committed
    assert 'UPDATE public."ATENCION_LIMPIEZA"' in db.calls[-2][0]
    assert 'INSERT INTO public."HISTORIAL_ASIGNACION"' in db.calls[-1][0]


def test_review_outside_municipality_cannot_be_approved(municipal_db):
    db, service = municipal_db([None, {'idReporte': 8}, None])
    with pytest.raises(HTTPException) as error:
        service.review(8, {'revision': 'aprobado', 'validacionTerritorial': 'fuera'}, {'idUsuario': 1})
    assert error.value.status_code == 409 and db.rolled_back
    assert all(not statement.startswith('UPDATE') for statement, _ in db.calls)


def test_administrator_cannot_deactivate_own_account(municipal_db):
    db, service = municipal_db([None, {'idUsuario': 1}])
    with pytest.raises(HTTPException) as error:
        service.save_account(1, {'activo': False, 'rol': 'ciudadano'}, {'idUsuario': 1})
    assert error.value.status_code == 409 and len(db.calls) == 2


@pytest.mark.parametrize('role,owner,crew', [('ciudadano', 10, None), ('cuadrilla', None, 10), ('administrador', None, None)])
def test_service_applies_report_scope_by_role(role, owner, crew):
    repository = Mock(spec=workflow_repository.WorkflowRepository)
    WorkflowService(repository).reports({'idUsuario': 10, 'rol': role})
    repository.reports.assert_called_once_with(owner_id=owner, crew_user_id=crew)
