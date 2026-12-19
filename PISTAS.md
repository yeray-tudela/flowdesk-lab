# 💡 Pistas escalonadas

Lee **solo la siguiente** pista que necesites. No las leas todas de golpe: el
objetivo es que descubras tú, no que te den la solución. Los payloads exactos
están en `_solucion_/WALKTHROUGH.md` (spoiler total), úsalo como último recurso.

---

## Fase 1 — Reconocimiento
- **1.1** Escanea todos los puertos del objetivo con `nmap`. ¿Qué servicios ves?
- **1.2** Hay un servicio web y uno de acceso remoto. La web casi siempre es la
  superficie más jugosa para empezar. Mírala en el navegador.
- **1.3** El `robots.txt` del sitio es muy hablador. ¿Qué rutas pide no indexar?

## Fase 2 — Enumeración de la aplicación
- **2.1** Regístrate y explora: Tareas, Equipo, Perfil. ¿Dónde puedes introducir
  texto que luego la aplicación te devuelve renderizado?
- **2.2** Prueba XSS/HTML injection primero (es rápido). Verás que **no** funciona:
  descártalo, como en un pentest real.
- **2.3** La función en **beta** del perfil ("Share Card") genera una página a
  partir de tus datos. Las funciones a medio pulir son oro. ¿Qué pasa si tu
  "biografía" contiene una expresión de plantilla en vez de texto normal?

## Fase 3 — SSTI → RCE
- **3.1** Prueba de concepto de SSTI: mete `{{7*7}}` en un campo del perfil y
  abre tu Share Card. Si ves **49**, el servidor está evaluando plantillas.
- **3.2** El motor es **Jinja2** (Python). Busca "Jinja2 SSTI to RCE payload".
  La idea: desde el contexto de la plantilla, alcanzar el módulo `os` de Python.
- **3.3** Con RCE, ejecuta `id` / `whoami`. ¿Qué usuario corre la web?
  (pista: un usuario *de servicio*, no root).

## Fase 4 — De RCE a shell interactiva
- **4.1** Ejecutar comandos de uno en uno por la web es incómodo. Lánzate una
  **reverse shell**: ponte en escucha en Kali (`nc -lvnp 4444`) y haz que el
  servidor te conecte de vuelta.
- **4.2** Si el payload "se rompe" al enviarlo por la URL, recuerda que viaja en
  una petición web: prueba a **URL-encodearlo** (Burp → Decoder) antes de enviarlo.

## Fase 5 — Movimiento lateral
- **5.1** Como `flowdesk_svc`, busca ficheros de configuración legibles fuera de
  lo normal. Piensa en servicios que necesiten credenciales (correo/SMTP…).
  Mira bajo `/opt`.
- **5.2** Esa credencial pertenece a un usuario del sistema. ¿Recuerdas el otro
  servicio del `nmap`? Úsala para entrar **por SSH** como ese usuario
  (o `su` a él). Ya tienes tu primera flag: `user.txt`.

## Fase 6 — Escalada a root
- **6.1** Ya como ese usuario, pregunta qué puedes ejecutar con privilegios:
  `sudo -l`.
- **6.2** Puedes ejecutar **un binario** como root sin contraseña. Ese binario
  tiene una forma conocida de darte una shell. Búscalo en **GTFOBins**
  (gtfobins.github.io), sección **sudo**.
- **6.3** Ejecuta esa línea de GTFOBins con `sudo`. Comprueba `whoami` → `root`.
  Lee `/root/root.txt`. 🏁

---

¿Sigues bloqueado tras usar la última pista de una fase? Entonces sí, abre
`_solucion_/WALKTHROUGH.md` por esa fase concreta. Pero inténtalo tú primero 💪
