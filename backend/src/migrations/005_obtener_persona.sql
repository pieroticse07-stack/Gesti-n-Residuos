-- Consulta por identificador usada por PersonaRepository.get.
-- Solo lectura: no modifica registros, tablas ni claves.
CREATE OR REPLACE FUNCTION public.obtener_persona(p_id bigint)
RETURNS TABLE (
    "idPersona" bigint,
    nombres varchar,
    apellidos varchar,
    dni varchar,
    telefono varchar
)
LANGUAGE sql
STABLE
SECURITY INVOKER
SET search_path = ''
AS $$
    SELECT p."idPersona", p.nombres, p.apellidos, p.dni, p.telefono
    FROM public."Persona" AS p
    WHERE p."idPersona" = p_id;
$$;

-- El propietario (la conexión privada del backend) conserva EXECUTE.
-- La función no se expone para su ejecución con las claves públicas de Supabase.
REVOKE ALL ON FUNCTION public.obtener_persona(bigint) FROM PUBLIC, anon, authenticated;
