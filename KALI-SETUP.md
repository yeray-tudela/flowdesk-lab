# 🐉 Configuración de Kali + red

Objetivo: que tu **Kali** (atacante) alcance al **contenedor FlowDesk**
(víctima) corriendo en Docker sobre tu Ubuntu.

Herramientas que usarás (ya vienen en Kali): `nmap`, `ffuf`/`gobuster`,
`burpsuite`, `netcat` (`nc`), `curl`, `ssh`.

---

## 1. Red de la VM Kali (VirtualBox)

1. Kali apagada → **Configuración → Red → Adaptador 1**.
2. "Conectado a" = **Adaptador puente (Bridged)**. Elige tu tarjeta real
   (Wi-Fi o Ethernet de tu equipo).
3. Arranca Kali. Comprueba su IP:
   ```bash
   ip -4 a | grep inet      # p.ej. 192.168.1.50  -> esta es KALI
   ```

En tu **Ubuntu** (host de Docker), mira su IP en la LAN:
```bash
ip -4 a | grep inet          # p.ej. 192.168.1.40  -> esta es TARGET (opción A)
```

---

## 2. Dos formas de exponer el objetivo

### Opción A — Sencilla (puertos publicados en el host)
`docker compose up -d` publica 80/443/22 en tu Ubuntu. Desde Kali, el objetivo
**es la IP de tu Ubuntu**:
```bash
nmap -sC -sV -p- 192.168.1.40
```
⚠️ Si tu Ubuntu ya usa el **22** (su propio SSH), Docker no podrá publicarlo.
Edita `docker-compose.yml`: cambia `"22:22"` por `"2222:22"` y escanea
`nmap -p2222 192.168.1.40` (en el walkthrough, usa el puerto 2222 para SSH).

### Opción B — Realista (el contenedor tiene su propia IP · macvlan)
Hace que la víctima aparezca como **una máquina más de tu red**, con su propia
IP — así el nmap descubre un host independiente (más realista y mejor para el
vídeo). En tu **Ubuntu**, sustituye `eth0` por tu interfaz y ajusta la subred:

```bash
# 1) crear red macvlan (ajusta subnet/gateway/parent a tu LAN)
docker network create -d macvlan \
  --subnet=192.168.1.0/24 --gateway=192.168.1.1 \
  -o parent=eth0 labnet

# 2) arrancar el lab en esa red con una IP fija libre de tu LAN
docker run -d --name flowdesk-lab --hostname flowdesk-web-01 \
  --network labnet --ip 192.168.1.80 flowdesk-lab
```
Ahora **TARGET = 192.168.1.80** y tiene sus puertos 22/80/443 nativos:
```bash
nmap -sC -sV -p- 192.168.1.80
```
> Nota macvlan: por diseño, el **host** no puede hablar con el contenedor por esa
> IP (sí el resto de la LAN, incluida Kali). Es lo normal; ataca desde Kali.

---

## 3. (Opcional) nombre bonito en Kali
```bash
echo "192.168.1.80  flowdesk.local" | sudo tee -a /etc/hosts
# luego:  http://flowdesk.local/
```

---

## 4. Recordatorio para la reverse shell
En el payload de reverse shell, **KALI** es la IP de tu Kali (paso 1) y el
puerto el que pongas a la escucha:
```bash
# en Kali:
nc -lvnp 4444
```
El servidor víctima debe poder conectarse de vuelta a esa IP:puerto (con Kali
bridged en la misma LAN, funciona).

---

## 5. Comprobación rápida de conectividad
Desde Kali, antes de empezar:
```bash
ping -c2 TARGET
curl -s -o /dev/null -w "%{http_code}\n" http://TARGET/      # debe dar 200
```
Si ves `200`, ya puedes seguir el `BRIEFING.md`. ¡A cazar! 🏹
