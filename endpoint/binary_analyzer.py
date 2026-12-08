import re

# Funciones de C conocidas por ser propensas a Buffer Overflows.
DANGEROUS_C_FUNCTIONS = ["strcpy", "strcat", "sprintf", "gets", "scanf"]

# El nombre debe aparecer como simbolo completo: sin letras/digitos/_ pegados.
# Asi 'gets' no coincide con 'getsockopt' ni 'scanf' con 'sscanf'.
_PATRON = re.compile(
    rb"(?<![A-Za-z0-9_])(" + b"|".join(f.encode() for f in DANGEROUS_C_FUNCTIONS) + rb")(?![A-Za-z0-9_])"
)

MAX_BYTES = 50 * 1024 * 1024  # no analizar mas de 50 MB por archivo


def tipo_ejecutable(filepath):
    """Devuelve 'PE', 'ELF' o None segun la cabecera del archivo."""
    try:
        with open(filepath, "rb") as f:
            cabecera = f.read(4)
    except OSError:
        return None
    if cabecera[:2] == b"MZ":
        return "PE"
    if cabecera == b"\x7fELF":
        return "ELF"
    return None


def analyze_binary(filepath):
    """Busca funciones inseguras de C en un ejecutable ELF o PE.

    Retorna la lista (ordenada) de funciones peligrosas encontradas.
    Los archivos que no son ejecutables compilados se ignoran.
    """
    if tipo_ejecutable(filepath) is None:
        return []
    try:
        with open(filepath, "rb") as f:
            content = f.read(MAX_BYTES)
    except OSError as e:
        print(f"[!] Error analizando binario {filepath}: {e}")
        return []
    return sorted({m.decode() for m in _PATRON.findall(content)})
