# Ports ouverts — VPS `vps-77e6c7f2`

Source : sorties `sudo ss -lntup` et `sudo systemctl list-units --type=service --state=running`.

## Résumé

- Les ports exposés publiquement sont principalement gérés par :
  - **`sshd`** (SSH) : `54321/tcp` et `56420/tcp`
  - **`docker-proxy`** (ports publiés de containers Docker) : `53/tcp+udp` (DNS) et `80/tcp` (Web)
- Services système réseau observés :
  - **`systemd-networkd`** : DHCP client (`68/udp` sur `ens3`)
  - **`systemd-resolved`** : LLMNR (`5355/tcp+udp`)

## Détail par port

### DNS

- **53/udp (IPv4)** : `0.0.0.0:53` → process `docker-proxy` (pid `574776`)
- **53/udp (IPv6)** : `[::]:53` → process `docker-proxy` (pid `574782`)
- **53/tcp (IPv4)** : `0.0.0.0:53` → process `docker-proxy` (pid `574755`)
- **53/tcp (IPv6)** : `[::]:53` → process `docker-proxy` (pid `574762`)

Interprétation :
- Ces `docker-proxy` correspondent à la publication des ports DNS du container **Bind** (`dns`, image `woody-dns:latest`) via `-p 53:53/udp` et `-p 53:53/tcp`.

### Web

- **80/tcp (IPv4)** : `0.0.0.0:80` → process `docker-proxy` (pid `578661`)
- **80/tcp (IPv6)** : `[::]:80` → process `docker-proxy` (pid `578667`)

Interprétation :
- Ces `docker-proxy` correspondent à la publication du port HTTP du container **nginx** TP5 (`tp5-web-1`, image `nginx:stable`) via `-p 80:80`.

### SSH

- **54321/tcp (IPv4)** : `0.0.0.0:54321` → process `sshd` (pid `513141`)
- **54321/tcp (IPv6)** : `[::]:54321` → process `sshd` (pid `513141`)
- **56420/tcp (IPv4)** : `0.0.0.0:56420` → process `sshd` (pid `513141`)
- **56420/tcp (IPv6)** : `[::]:56420` → process `sshd` (pid `513141`)

Services systemd associés :
- `ssh.service` (OpenBSD Secure Shell server) : **running**

### Réseau / résolution de noms (services système)

- **68/udp (IPv4)** : `91.134.137.153%ens3:68` → `systemd-network` (pid `479`)  
  Rôle : client DHCP sur l’interface `ens3`.

- **5355/udp (IPv4)** : `0.0.0.0:5355` → `systemd-resolve` (pid `247561`)
- **5355/udp (IPv6)** : `[::]:5355` → `systemd-resolve` (pid `247561`)
- **5355/tcp (IPv4)** : `0.0.0.0:5355` → `systemd-resolve` (pid `247561`)
- **5355/tcp (IPv6)** : `[::]:5355` → `systemd-resolve` (pid `247561`)

Services systemd associés :
- `systemd-networkd.service` : **running**
- `systemd-resolved.service` : **running**

## Correspondance “docker-proxy → container”

Pour lister les containers et les ports qu’ils publient :

```bash
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}"
```

Dans ton cas (au moment de la capture) :
- `dns` publie `53/tcp` + `53/udp` (DNS)
- `tp5-web-1` publie `80/tcp` (HTTP)

