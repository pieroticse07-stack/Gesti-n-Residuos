"""Inicialización explícita: no modifica tablas al arrancar el servidor."""

from pathlib import Path

import psycopg

from backend.database import DatabaseNotConfiguredError, connection


def run() -> None:
    try:
        with connection() as conn:
            for name in ("001_persona.sql", "005_obtener_persona.sql"):
                sql = (Path(__file__).parent / "migrations" / name).read_text(encoding="utf-8")
                conn.execute(sql, prepare=False)
            conn.execute('SELECT "idPersona", nombres, apellidos, dni, telefono FROM public."Persona" LIMIT 0')
    except DatabaseNotConfiguredError:
        raise SystemExit("Configura DATABASE_URL en backend/.env antes de crear la tabla.") from None
    except psycopg.Error as exc:
        raise SystemExit(
            f"No se pudo inicializar Persona ({type(exc).__name__}). "
            "Revisa la conexión y si existe una tabla con otra estructura."
        ) from None
    print("Tabla Persona preparada. Conexión PostgreSQL/Supabase verificada.")


def apply_persona_function() -> None:
    """Aplica únicamente la función en una base de datos existente."""
    sql = (Path(__file__).parent / "migrations" / "005_obtener_persona.sql").read_text(encoding="utf-8")
    try:
        with connection() as conn:
            conn.execute(sql, prepare=False)
            conn.execute('SELECT * FROM public.obtener_persona(NULL::bigint)')
    except DatabaseNotConfiguredError:
        raise SystemExit("Configura DATABASE_URL antes de aplicar la función.") from None
    except psycopg.Error as exc:
        raise SystemExit(f"No se pudo aplicar obtener_persona ({type(exc).__name__}). No se confirmó la migración.") from None
    print("Función public.obtener_persona(bigint) aplicada y verificada.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Migraciones explícitas del módulo Persona.")
    parser.add_argument("--persona-function", action="store_true", help="Crear solo obtener_persona en una base existente.")
    args = parser.parse_args()
    if args.persona_function:
        apply_persona_function()
    else:
        run()
