# 📣 Guion para LinkedIn

Ángulo: **"Monté un laboratorio vulnerable con IA, sin saber la solución, y
luego lo exploté a ciegas."** Demuestra ofensiva + defensa + uso de herramientas
modernas, y es una historia original. Publica cuando tengas tus **capturas**.

---

## Opción 1 — Post (texto)

> 🔐 **Monté un laboratorio de pentesting vulnerable con IA… y luego lo hackeé a ciegas.**
>
> Para entender de verdad una cadena de explotación web completa hice algo distinto:
> usé IA para construir el entorno vulnerable **sin conocer yo la solución**, y
> después me enfrenté a él como en un pentest real.
>
> 🎯 El reto: de una web sin credenciales → a **root** en el servidor.
>
> La cadena que acabé encontrando:
> → Reconocimiento con **nmap**: SSH (22) y servidor web (80/443)
> → Enumeración de la app con **ffuf** + lectura del `robots.txt`
> → Descarté XSS e IDOR (callejones sin salida)…
> → …hasta dar con una **Server-Side Template Injection (SSTI)** en una función beta
> → De SSTI a **ejecución remota de comandos (RCE)**
> → **Reverse shell** como usuario de servicio
> → **Movimiento lateral por SSH** con una credencial filtrada en un `.env`
> → **Escalada de privilegios** vía `sudo` + **GTFOBins** → **root** 🏁
>
> Lo valioso no fue "conseguir root", sino **entender por qué cada paso habilita
> el siguiente** y, sobre todo, **cómo se remedia cada fallo**.
>
> 100% en un entorno aislado y controlado (Docker + VM de Kali). Nunca contra
> sistemas reales.
>
> Writeup completo paso a paso 👇 [enlace a tu GitHub/portfolio]
>
> #Ciberseguridad #Pentesting #BugBounty #SSTI #EthicalHacking #RedTeam #Hacking

---

## Opción 2 — Variante centrada en la skill ofensiva
(si prefieres restar protagonismo a la IA)

> 🔐 **De una web pública a root: así encadené una SSTI hasta comprometer el servidor.**
>
> Monté un laboratorio aislado para practicar una intrusión web completa y
> documentar cada decisión. Resumen de la cadena: recon con nmap → SSTI en una
> función beta → RCE → reverse shell → credencial reutilizada → SSH lateral →
> `sudo` mal configurado (GTFOBins) → root.
>
> En el writeup explico el **porqué** de cada paso y la **remediación** de cada
> fallo. Entorno 100% controlado. 👇 [enlace]
>
> #Pentesting #CiberSeguridad #BugBounty #SSTI #EthicalHacking

---

## Carrusel (PDF, 8 láminas)

1. **Portada** — "De una web pública a ROOT 🏴‍☠️" + subtítulo "lab montado con IA,
   explotado a ciegas". Fondo oscuro, tu @ y logo.
2. **El setup** — diagrama Kali → (nginx/ssh) target en Docker. "Entorno aislado".
3. **Recon** — captura del `nmap`: 22/80/443. "Siempre se empieza enumerando."
4. **La pista** — `robots.txt` + la función *Share Card (beta)*. "Lo beta es oro."
5. **SSTI** — captura de `{{7*7}} = 49`. Explica en 2 líneas qué es una SSTI.
6. **SSTI → RCE → shell** — captura de la reverse shell. "Ejecuto comandos en el server."
7. **Lateral + privesc** — `notifier.env` con la credencial → `ssh` → `sudo -l` →
   GTFOBins → `whoami: root`. Las dos flags.
8. **Remediación + CTA** — 3 bullets de cómo se arregla (SSTI, secretos, sudo) +
   "Writeup completo en mi perfil / comentarios 👇". Pide guardar/compartir.

### Consejos de publicación
- Sube el **carrusel como PDF** (mejor alcance que una imagen suelta).
- Pon el **enlace al writeup en el primer comentario**, no en el post.
- Responde a cada comentario las primeras 2 h (empuja el alcance).
- Difumina/!cambia nombres de flags y credenciales en capturas (son de lab, pero
  acostúmbrate a la higiene de no filtrar secretos reales).
- Añade 1 línea de contexto legal: "entorno de laboratorio propio y autorizado".

---

## Checklist de capturas a tomar mientras resuelves
- [ ] `nmap` con los 3 puertos
- [ ] La web FlowDesk (landing + login) — se ve profesional
- [ ] `robots.txt`
- [ ] `{{7*7}}` → 49 en la Share Card
- [ ] RCE mostrando `id` / `whoami` (flowdesk_svc)
- [ ] Reverse shell recibida en Kali (`nc -lvnp 4444`)
- [ ] `notifier.env` con la credencial
- [ ] `ssh m.keller@target` + `user.txt`
- [ ] `sudo -l`
- [ ] `whoami: root` + `root.txt`
