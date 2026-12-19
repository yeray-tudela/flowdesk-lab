# ===========================================================================
#  FlowDesk - servidor vulnerable (laboratorio de pentesting)
#  Simula un servidor real:  nginx (80/443) + app Flask (gunicorn) + OpenSSH (22)
#  Cadena objetivo:  SSTI -> RCE -> reverse shell -> lateral SSH -> root
# ===========================================================================
FROM python:3.12-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive
LABEL maintainer="flowdesk-ops" description="FlowDesk web server (lab)"

# --- paquetes de un servidor realista ---
RUN apt-get update && apt-get install -y --no-install-recommends \
        nginx openssh-server supervisor sudo openssl ca-certificates \
        procps iproute2 iputils-ping curl netcat-openbsd findutils \
        coreutils less nano vim-tiny \
    && rm -rf /var/lib/apt/lists/*

# --- dependencias de la app ---
COPY app/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# --- codigo de la app ---
COPY app/ /app/

# ---------------------------------------------------------------------------
# Usuarios del sistema (como en un servidor real)
#   flowdesk_svc : cuenta de servicio que levanta la web (bajo privilegio)
#   m.keller     : ingeniero backend  (siguiente salto lateral)
#   dana.reyes / l.ferraro : ruido / otros miembros del equipo
# ---------------------------------------------------------------------------
RUN useradd -m -s /bin/bash flowdesk_svc \
    && useradd -m -s /bin/bash m.keller \
    && useradd -m -s /bin/bash dana.reyes \
    && useradd -m -s /bin/bash l.ferraro \
    && echo 'm.keller:N0tify!Mailer-24'   | chpasswd \
    && echo 'dana.reyes:spring-2025-reyes' | chpasswd \
    && echo 'l.ferraro:ferraro.local.9'    | chpasswd \
    && passwd -l root

# ---------------------------------------------------------------------------
# Config interna del notificador, legible por todos (quedo con permisos 644
# por un error de despliegue). Filtra la credencial SMTP de m.keller.
# ---------------------------------------------------------------------------
RUN mkdir -p /opt/flowdesk/shared \
    && printf '%s\n' \
        '# flowdesk notifier service - internal config' \
        '# TODO(devops): mover a secret manager, quitar de la ruta compartida' \
        'SMTP_HOST=smtp.flowdesk.local' \
        'SMTP_PORT=587' \
        'SMTP_FROM=notificaciones@flowdesk.local' \
        'SMTP_USER=m.keller' \
        'SMTP_PASSWORD=N0tify!Mailer-24' \
        > /opt/flowdesk/shared/notifier.env \
    && chmod 644 /opt/flowdesk/shared/notifier.env

# ---------------------------------------------------------------------------
# sudoers: m.keller puede ejecutar un binario como root SIN password.
# (mala configuracion clasica -> GTFOBins -> root)
# ---------------------------------------------------------------------------
RUN echo 'm.keller ALL=(root) NOPASSWD: /usr/bin/find' > /etc/sudoers.d/flowdesk \
    && chmod 440 /etc/sudoers.d/flowdesk

# ---------------------------------------------------------------------------
# Flags del reto (opacas a proposito)
# ---------------------------------------------------------------------------
RUN echo 'FD{7a1c9e34b8d2f061}' > /home/m.keller/user.txt \
    && chown m.keller:m.keller /home/m.keller/user.txt \
    && chmod 640 /home/m.keller/user.txt \
    && echo 'FD{e05b2f9c4417a8dd}' > /root/root.txt \
    && chmod 600 /root/root.txt

RUN chown -R flowdesk_svc:flowdesk_svc /app

# --- OpenSSH ---
RUN mkdir -p /run/sshd \
    && ssh-keygen -A \
    && printf '%s\n' 'PasswordAuthentication yes' 'PermitRootLogin no' \
        'KbdInteractiveAuthentication no' \
        > /etc/ssh/sshd_config.d/flowdesk.conf

# --- nginx + certificado autofirmado para 443 ---
RUN rm -f /etc/nginx/sites-enabled/default \
    && mkdir -p /etc/nginx/ssl \
    && openssl req -x509 -nodes -newkey rsa:2048 -days 825 \
        -keyout /etc/nginx/ssl/flowdesk.key \
        -out /etc/nginx/ssl/flowdesk.crt \
        -subj "/C=ES/O=FlowDesk Inc./CN=flowdesk.local"
COPY nginx/flowdesk.conf /etc/nginx/conf.d/flowdesk.conf

# --- supervisor orquesta sshd + gunicorn + nginx ---
COPY supervisord.conf /etc/supervisord.conf

EXPOSE 22 80 443
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisord.conf"]
