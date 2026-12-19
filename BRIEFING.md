# 🎯 Briefing — Auditoría de FlowDesk

Simula un encargo real. Léelo como si te lo mandara un cliente.

---

**Cliente:** FlowDesk Inc.
**Activo:** servidor `flowdesk-web-01` (la IP te la dará tu red — ver `KALI-SETUP.md`).
**Tipo:** caja negra. No se te entregan credenciales ni código fuente.

## Alcance
- El servidor `flowdesk-web-01` y **solo** ese host.
- Todos sus puertos y servicios.
- La aplicación web FlowDesk alojada en él.

## Fuera de alcance
- Cualquier otra máquina de la red.
- Ataques de denegación de servicio (DoS).

## Objetivo
Demostrar impacto real consiguiendo acceso al servidor y **máximos privilegios**:

1. 🏁 **Flag de usuario** — fichero `user.txt` en el home de un usuario del sistema.
2. 🏁 **Flag de root** — fichero `root.txt` en `/root`.

Para cada flag, documenta: **cómo** la conseguiste, **qué** la hizo posible y
**cómo se remedia**. Ese "cómo se remedia" es lo que convierte un writeup en
algo que a una empresa le interesa leer.

## Reglas de compromiso
- Entorno **aislado y autorizado** (es tu lab). Nada de sistemas reales.
- Toma **capturas y notas de cada paso** desde el principio: son la materia
  prima de tu writeup y de tu carrusel de LinkedIn.

## Pista de arranque (gratis)
Todo pentest empieza igual: **reconocimiento**. ¿Qué puertos y servicios
expone el objetivo? Empieza por ahí y deja que cada hallazgo te lleve al
siguiente.

> ¿Atascado más de ~20 min en un punto? Abre `PISTAS.md` y lee **solo** la
> siguiente pista. Aprender es avanzar, no quedarse bloqueado.
