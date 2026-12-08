// Sustituye al plugin plugins/detector_password.py (el motor Rust usa YARA).
rule Robo_Credenciales_Locales {
    meta:
        description = "El script intenta extraer contrasenas de usuarios locales"
    strings:
        $a = "password" nocase
        $b = "net user" nocase
    condition:
        filesize < 5MB and $a and $b
}

rule Robo_Credenciales_Correo {
    meta:
        description = "Posible robo de credenciales de correo"
    strings:
        $a = "contraseña" nocase
        $b = "correo" nocase
    condition:
        filesize < 5MB and $a and $b
}
