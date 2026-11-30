"""Persistencia de usuarios y sesiones; sin validación de contraseñas ni roles."""
from backend.database import connection


USER_SELECT = '''SELECT u."idUsuario",u."idPersona",u.correo,r."nombreRol" AS rol,
 p.nombres,p.apellidos FROM public."USUARIO_SISTEMA" u
 JOIN public."ROL" r ON r."idRol"=u."idRol"
 JOIN public."Persona" p ON p."idPersona"=u."idPersona" '''


class AuthRepository:
    def transaction(self):
        return connection()

    def user_for_session(self, conn, token_digest):
        return conn.execute(USER_SELECT + '''JOIN public."SESION" s ON s."idUsuario"=u."idUsuario"
        WHERE s.token=%s AND s.expira>now() AND u."fechaEliminacion" IS NULL AND r.activo''',
            (token_digest,)).fetchone()

    def delete_expired_sessions(self, conn):
        conn.execute('DELETE FROM public."SESION" WHERE expira < now()')

    def insert_session(self, conn, token_digest, user_id, expires):
        conn.execute('INSERT INTO public."SESION" (token,"idUsuario",expira) VALUES (%s,%s,%s)',
                     (token_digest, user_id, expires))

    def insert_person(self, conn, persona):
        return conn.execute(
            'INSERT INTO public."Persona" (nombres,apellidos,dni,telefono) VALUES (%s,%s,%s,%s) RETURNING "idPersona"',
            (persona.nombres, persona.apellidos, persona.dni, persona.telefono)).fetchone()

    def insert_citizen(self, conn, person_id, email, password_digest):
        return conn.execute('''INSERT INTO public."USUARIO_SISTEMA" ("idPersona","idRol",correo,password)
        VALUES (%s,(SELECT "idRol" FROM public."ROL" WHERE "nombreRol"='ciudadano' AND activo),%s,%s) RETURNING "idUsuario"''',
            (person_id, email, password_digest)).fetchone()

    def user_by_id(self, conn, user_id):
        return conn.execute(USER_SELECT + 'WHERE u."idUsuario"=%s', (user_id,)).fetchone()

    def credentials_by_email(self, conn, email):
        return conn.execute('''SELECT u."idUsuario",u.password FROM public."USUARIO_SISTEMA" u
        JOIN public."ROL" r ON r."idRol"=u."idRol" WHERE u.correo=%s AND u."fechaEliminacion" IS NULL AND r.activo''',
            (email,)).fetchone()

    def delete_session(self, conn, token_digest):
        conn.execute('DELETE FROM public."SESION" WHERE token=%s', (token_digest,))

    def person_by_id(self, conn, person_id):
        return conn.execute('SELECT "idPersona" FROM public."Persona" WHERE "idPersona"=%s',
                            (person_id,)).fetchone()

    def active_role(self, conn, name):
        return conn.execute('SELECT "idRol" FROM public."ROL" WHERE "nombreRol"=%s AND activo',
                            (name,)).fetchone()

    def insert_staff(self, conn, person_id, role_id, email, password_digest):
        return conn.execute('''INSERT INTO public."USUARIO_SISTEMA" ("idPersona","idRol",correo,password)
        VALUES (%s,%s,%s,%s) RETURNING "idUsuario",correo''',
            (person_id, role_id, email, password_digest)).fetchone()
