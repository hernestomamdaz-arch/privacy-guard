# Cómo se financia Kairo

Kairo es **software libre (GPL-3.0)**. La regla principal es sencilla:

> **Ninguna función de la shell se cobra.** Todo el código está en este repositorio y cualquiera puede compilarlo, usarlo y modificarlo.

Lo que se ofrece a cambio de dinero son cosas que no son código de la shell: contenido, tiempo y reconocimiento.

## Fuentes de ingresos

| Vía | Qué es | Dónde aparece |
|---|---|---|
| **Patrocinio mensual** | GitHub Sponsors (o Open Collective). Niveles con nombre en el README y voto en la hoja de ruta | Botón «Sponsor» de GitHub y pestaña «Apoyar» |
| **Donaciones puntuales** | Ko-fi / Buy Me a Coffee | Pestaña «Apoyar» |
| **Packs premium** | Fondos 4K, temas con esquemas ajustados a mano, sets de iconos. Se venden en itch.io / Gumroad / Lemon Squeezy | Pestaña «Apoyar» → «Packs premium» |
| **Soporte de pago** | Instalación guiada por videollamada, configuración a medida | Pestaña «Apoyar» |
| **Plugins de terceros** | Los autores pueden enlazar sus propias tiendas desde sus plugins | README de cada plugin |

## Cómo está hecho en el código

- El catálogo es un archivo local: `store/catalog.json` (se instala en `~/.local/share/kairo/catalog.json`).
- **Kairo Ajustes no se conecta a internet**: solo abre un enlace en el navegador cuando el usuario pulsa un botón, y únicamente si es `https://`.
- No hay anuncios, ni telemetría, ni avisos insistentes. La pestaña «Apoyar» es una más.

Para usar tus cuentas reales, sustituye `TU-USUARIO` en:
- `store/catalog.json`
- `.github/FUNDING.yml`
- `install.sh` y `packaging/arch/PKGBUILD` (URL del repositorio)

## Licencias de los packs premium

El código es GPL, pero los **contenidos creativos** (fondos, ilustraciones, sonidos) pueden distribuirse con otra licencia, por ejemplo uso personal sin redistribución. Mantenlos **fuera de este repositorio**: si se suben aquí, quedan bajo la licencia del repositorio.

Los temas que sean solo QML o configuración se pueden vender, pero si derivan de código GPL deben seguir siendo GPL. En ese caso se vende la comodidad (empaquetado, soporte, actualizaciones) y no la exclusividad.

## Ideas para más adelante

- Un «pack de fundador» para los primeros patrocinadores.
- Catálogo remoto opcional (desactivado por defecto) para actualizar los packs sin publicar una versión nueva.
- Programa de reparto de ingresos con autores de temas de la comunidad.
