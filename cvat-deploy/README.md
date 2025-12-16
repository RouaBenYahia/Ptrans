# CVAT Deployment with Ansible

This directory contains an Ansible playbook to deploy [CVAT](https://github.com/cvat-ai/cvat) (Computer Vision Annotation Tool) on a remote server using Podman as the container runtime.

## Installation Steps

### 1. Install Requirements

Install Ansible and its dependencies:

```bash
pip install -r requirements.txt
```

This will install `ansible-core==2.20.1`.

### 2. Create Hosts Inventory File

Create a `hosts.ini` file based on the provided example at `hosts.example.ini`

### 3. [Optional] Modify the Playbook

You may need to customize [deploy_cvat.yaml](deploy_cvat.yaml) according to your infrastructure:

#### Common Modifications:

- **CVAT Version** (line 7):
  ```yaml
  cvat_version: "v2.51.0"  # Change to desired version
  ```

- **Proxy Settings** (lines 11-15):
  ```yaml
  proxy_url: "http://cache.etu.univ-nantes.fr:3128"
  ```
  Remove or modify if you don't use a proxy server.

- **Port Mappings** ([deploy_cvat.yaml:111-112](deploy_cvat.yaml#L111-L112)):
  ```yaml
  ports:
    - "8081:8080"  # CVAT web interface
    - "8090:8090"  # Traefik dashboard
  ```

- **VPN Interface** (line 50):
  The playbook automatically detects the VPN IP from the interface specified in `hosts.ini`. Ensure the `vpn_interface` variable matches your VPN connection (e.g., `tun0`, `wg0`, `vpn0`).

### 4. Run the Deployment

Execute the Ansible playbook:

```bash
ansible-playbook -i hosts.ini deploy_cvat.yaml
```

The deployment process will:
1. Install docker-compose binary to `~/.local/bin/`
2. Clone CVAT repository (version specified in playbook)
3. Detect VPN IP address from the specified interface
4. Configure Podman socket for rootless containers
5. Set up proxy settings for Podman (if configured)
6. Create docker-compose override for Podman compatibility
7. Start CVAT services using docker-compose

## Post-Deployment

Once deployment completes successfully, you'll see:

```
CVAT Deployed! Access it at http://<vpn_ip>:8081
```

### Accessing CVAT

- **Web Interface:** `http://<vpn_ip>:8081`
- **Traefik Dashboard:** `http://<vpn_ip>:8090`

### Default Credentials

On first access, you'll need to create an admin user. SSH into the server and run:

```bash
cd ~/cvat-2.51.0
~/.local/bin/docker-compose exec cvat_server python manage.py createsuperuser
```

## What This Playbook Does

1. **Docker-Compose Installation:** Downloads docker-compose v2.29.1 binary to the user's local bin directory
2. **CVAT Source:** Clones the official CVAT repository at the specified version tag
3. **Network Configuration:** Automatically detects the VPN IP address for CVAT_HOST
4. **Podman Integration:** Configures rootless Podman to work with docker-compose via Unix socket
5. **Proxy Setup:** Configures proxy environment variables for container image pulls (if applicable)
6. **Service Deployment:** Starts all CVAT services (web server, database, Redis, etc.) in detached mode

## Troubleshooting

### VPN Connection Issues
If you get "VPN IP is missing" error:
- Verify VPN is connected on the remote machine: `ip addr show <vpn_interface>`
- Ensure `vpn_interface` in [hosts.ini](hosts.ini) matches your actual VPN interface name

### Podman Socket Issues
If containers fail to start:
```bash
# On remote machine, check Podman socket status
systemctl --user status podman.socket
```

### Port Conflicts
If port 8081 is already in use, modify the port mapping in [deploy_cvat.yaml:111](deploy_cvat.yaml#L111).

### Proxy Issues
If image pulls fail and you don't use a proxy, remove or comment out the `proxy_url` variable and related environment configurations.

## Managing CVAT Services

SSH into the remote server and navigate to the CVAT directory:

```bash
cd ~/cvat-2.51.0
```

### View running containers
```bash
~/.local/bin/docker-compose ps
```

### View logs
```bash
~/.local/bin/docker-compose logs -f
```

### Stop CVAT
```bash
~/.local/bin/docker-compose down
```

### Restart CVAT
```bash
~/.local/bin/docker-compose restart
```

## Architecture Notes

- **Rootless Podman:** This deployment uses Podman in rootless mode for better security
- **Docker Socket Mapping:** The playbook maps Podman's socket to `/var/run/docker.sock` for docker-compose compatibility
- **Systemd Lingering:** Enabled to allow user services to run after logout
- **Traefik Proxy:** CVAT uses Traefik as a reverse proxy with SELinux labels disabled for Podman compatibility

## Version Information

- **CVAT Version:** v2.51.0 (configurable)
- **Docker-Compose:** v2.29.1
- **Ansible Core:** 2.20.1

## References

- [CVAT Official Documentation](https://docs.cvat.ai/)
- [CVAT GitHub Repository](https://github.com/cvat-ai/cvat)
- [Podman Documentation](https://docs.podman.io/)
