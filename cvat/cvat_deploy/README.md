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
