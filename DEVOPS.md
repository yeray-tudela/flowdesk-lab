# DevOps — cómo se construye y publica FlowDesk

Esta parte documenta el lado de infraestructura del laboratorio: cómo se empaqueta en Docker,
cómo se versiona en Git y cómo un pipeline de CI/CD construye y publica la imagen de forma
automática. El objetivo es que todo el proyecto sea reproducible con un solo comando.

```
Código (Git)  ──push──▶  GitHub Actions (CI/CD)  ──build──▶  imagen Docker  ──push──▶  registro (GHCR)
```

---

## 1. Contenerización (Docker)

Una **imagen** es la plantilla con todo lo necesario para ejecutar el servicio (sistema base,
dependencias y código). Un **contenedor** es una instancia en marcha de esa imagen. La imagen se
define en el `Dockerfile`.

### El `Dockerfile`
Partimos de `python:3.12-slim-bookworm` (Debian ligero con Python) y montamos encima un servidor
realista:

- **Paquetes del sistema:** `nginx`, `openssh-server`, `supervisor`, `openssl`, utilidades.
- **App Flask:** se instalan las dependencias de `app/requirements.txt` y se copia el código a `/app`.
- **Usuarios del sistema:** una cuenta de servicio sin privilegios (`flowdesk_svc`) que levanta la web,
  y otras cuentas que simulan al equipo.
- **nginx + TLS:** se genera un certificado autofirmado para servir también por HTTPS.
- **OpenSSH:** se habilita para simular acceso remoto real.
- **Arranque:** `supervisord` como proceso principal (`CMD`).

### Un contenedor, varios servicios: `supervisor`
Un contenedor ejecuta un solo proceso en primer plano. Para levantar **nginx + gunicorn + sshd** a la
vez dentro del mismo contenedor se usa **supervisor**, que arranca y vigila los tres
(ver `supervisord.conf`):

```
nginx  (:80 / :443)  ──▶  gunicorn (127.0.0.1:8000, app Flask)
sshd   (:22)
```

La web corre bajo `flowdesk_svc` con `gunicorn -w 1` (un worker, para que el estado en memoria sea
coherente).

### Orquestación: `docker-compose.yml`
Compose describe el servicio y el mapeo de puertos del host al contenedor:

| Host | Contenedor | Servicio |
|------|-----------|----------|
| 8080 | 80  | web (HTTP) |
| 8443 | 443 | web (HTTPS) |
| 2222 | 22  | SSH |

Con `restart: unless-stopped`, el contenedor vuelve a levantarse solo tras un reinicio.

```bash
docker compose up -d --build   # construir y arrancar
docker compose down            # parar y eliminar
```

---

## 2. Control de versiones (Git)

El proyecto se versiona en Git y se aloja en GitHub (rama `main`). El `.gitignore` excluye lo que no
debe subirse (cachés de Python, entornos, archivos de editor). Cada cambio es un *commit*; `git push`
lo envía al repositorio remoto, que es lo que dispara el pipeline.

---

## 3. Registro de imágenes (GHCR / Docker Hub)

Un **registro** (registry) es el "almacén" donde se publican las imágenes para poder descargarlas y
desplegarlas en cualquier máquina. Este repositorio publica en **GHCR** (GitHub Container Registry),
que viene integrado con el repo y no necesita credenciales externas.

Usar la imagen ya publicada:

```bash
docker pull ghcr.io/yeray-tudela/flowdesk-lab:latest
docker run -d -p 8080:80 -p 8443:443 -p 2222:22 ghcr.io/yeray-tudela/flowdesk-lab:latest
```

Se publican dos etiquetas: `latest` y una versión fija (`1.0.0`, versionado semántico
MAYOR.MENOR.PARCHE).

### Alternativa: publicar en Docker Hub
Si se quisiera publicar en Docker Hub en lugar de GHCR, el flujo es el mismo cambiando el *login* y
el nombre de la imagen. Se guardan dos **secrets** en el repo (`DOCKERHUB_USERNAME` y un
`DOCKERHUB_TOKEN`) y el paso de login pasa a ser:

```yaml
- uses: docker/login-action@v3
  with:
    username: ${{ secrets.DOCKERHUB_USERNAME }}
    password: ${{ secrets.DOCKERHUB_TOKEN }}
# imagen -> docker.io/<usuario>/flowdesk-lab:latest
```

Los secrets nunca se escriben en el código: se configuran en *Settings → Secrets and variables →
Actions*.

---

## 4. CI/CD (GitHub Actions)

**CI/CD** es automatizar la integración y la entrega: cada vez que se sube código, una serie de pasos
(un *pipeline*) se ejecutan solos en un servidor de GitHub. Aquí el pipeline construye la imagen y la
publica. Está en `.github/workflows/docker-build.yml`.

- **Cuándo se dispara (`on`):** en cada `push` a `main`, en cada *pull request*, y a mano
  (`workflow_dispatch`).
- **Dónde corre:** en un *runner* `ubuntu-latest` que GitHub levanta en cada ejecución.
- **Pasos (`steps`):**
  1. `checkout` — descarga el código del repo.
  2. `login` a GHCR con el token integrado (`GITHUB_TOKEN`), solo fuera de las PR.
  3. `setup-buildx` — prepara el motor de construcción.
  4. `build-push` — construye la imagen desde el `Dockerfile` y la publica.
- **Regla de seguridad:** en las *pull request* solo se **construye** (no se publica), para validar
  que el `Dockerfile` sigue sano sin exponer la imagen.

El resultado de la última ejecución se ve en el *badge* del README y en la pestaña **Actions** del repo.

---

## Flujo completo, de principio a fin

1. Escribo código y hago `git commit` + `git push` a `main`.
2. GitHub Actions detecta el push y lanza el pipeline.
3. El runner construye la imagen a partir del `Dockerfile`.
4. La imagen se publica en GHCR con las etiquetas `latest` y `1.0.0`.
5. Cualquiera puede `docker pull` + `docker run` esa imagen y tener el laboratorio funcionando.

Un solo `git push` deja una imagen lista para desplegar, sin pasos manuales.
