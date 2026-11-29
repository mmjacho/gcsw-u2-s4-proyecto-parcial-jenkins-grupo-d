# 1. Configuración Inicial

Este documento describe cómo se realizó la **configuración inicial** del proyecto: instalación de Jenkins con sus plugins y preparación del repositorio GitHub con código fuente, pruebas unitarias y `Jenkinsfile`.

---

## 1.1 Requisitos previos

| Herramienta | Versión usada / mínima | Uso |
| :--- | :--- | :--- |
| Docker Desktop | 29.x | Ejecuta Jenkins y la aplicación desplegada |
| Git | 2.x | Control de versiones |
| Jenkins | LTS (imagen `jenkins/jenkins:lts-jdk21`) | Servidor CI/CD |
| Python | 3.12 (en la imagen de despliegue) | Lenguaje de la aplicación |
| Flask / pytest | 3.0.3 / 8.3.3 | Framework web / pruebas unitarias |

> Completar en el informe las versiones exactas que muestre cada equipo (`docker --version`, pie de página de Jenkins, etc.).

---

## 1.2 Instalación de Jenkins (local con Docker)

Jenkins se ejecuta en un contenedor construido a partir de [`jenkins/Dockerfile`](../jenkins/Dockerfile), que añade a la imagen oficial:

- **Python 3 + venv** → necesarios para las etapas *Build* y *Test*.
- **Docker CLI** → necesario para la etapa *Deploy* (usa el demonio Docker del host mediante `/var/run/docker.sock`).
- **Plugins preinstalados** desde [`jenkins/plugins.txt`](../jenkins/plugins.txt).

### Pasos

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/mmjacho/gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d.git
   cd gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d
   ```
2. Construir y levantar Jenkins:
   ```bash
   docker compose -f jenkins/docker-compose.yml up -d --build
   ```
3. Obtener la contraseña inicial de administrador:
   ```bash
   docker exec jenkins-grupo-d cat /var/jenkins_home/secrets/initialAdminPassword
   ```
4. Abrir <http://localhost:8080>, pegar la contraseña y elegir **"Install suggested plugins"** (los plugins del proyecto ya vienen instalados).
5. Crear el usuario administrador y confirmar la URL de Jenkins (`http://localhost:8080/`).
6. 📸 Guardar capturas en [`docs/capturas/`](capturas/) (desbloqueo, plugins, panel principal).

### Plugins instalados

| Plugin | Propósito |
| :--- | :--- |
| `workflow-aggregator` (Pipeline) | Soporte de pipelines declarativos (`Jenkinsfile`) |
| `pipeline-stage-view` | Vista gráfica de las etapas Build / Test / Deploy |
| `timestamper` | Marcas de tiempo en la consola |
| `git`, `github`, `github-branch-source` | Checkout del repositorio y *trigger* por Webhook |
| `credentials-binding` | Manejo seguro de credenciales/tokens |
| `docker-workflow` | Pasos de Docker en el pipeline |
| `junit` | Publicación de resultados de pruebas unitarias |
| `mailer`, `email-ext` | Notificaciones por correo electrónico |

Para verificarlos: **Administrar Jenkins → Plugins → Installed plugins**.

---

## 1.3 Configuración del repositorio GitHub

El repositorio contiene todo lo necesario para que Jenkins construya, pruebe y despliegue la aplicación:

```text
gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d/
├── Jenkinsfile             # Pipeline declarativo: Checkout, Build, Test, Deploy
├── Dockerfile              # Imagen de despliegue de la aplicación
├── requirements.txt        # Dependencias Python (Flask, pytest)
├── src/
│   ├── calculadora.py      # Lógica de negocio (operaciones aritméticas)
│   └── app.py              # API REST Flask (/, /health, /api/<op>)
├── tests/
│   ├── test_calculadora.py # Pruebas unitarias de la lógica
│   └── test_app.py         # Pruebas unitarias de la API
├── jenkins/
│   ├── Dockerfile          # Imagen de Jenkins con Python + Docker CLI
│   ├── plugins.txt         # Plugins requeridos
│   └── docker-compose.yml  # Arranque de Jenkins local
└── docs/
    ├── 01-configuracion-inicial.md
    └── capturas/           # Evidencias (printscreens)
```

### Ejecutar las pruebas localmente (opcional)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
```

---

## 1.4 Crear el job del pipeline en Jenkins

1. En Jenkins: **Nueva tarea → nombre `pipeline-grupo-d` → Pipeline → OK**.
2. En la sección **Pipeline**:
   - *Definition*: **Pipeline script from SCM**
   - *SCM*: **Git**
   - *Repository URL*: `https://github.com/mmjacho/gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d.git`
   - *Branch Specifier*: `*/main`
   - *Script Path*: `Jenkinsfile`
3. Guardar y pulsar **Construir ahora** para validar que Jenkins lee el `Jenkinsfile`.
4. Verificar la aplicación desplegada en <http://localhost:5000/health>.

> La configuración del **Webhook** (disparo automático) y de las **notificaciones** corresponde al punto 3 (Automatización).

---

## 1.5 Problemas frecuentes

| Problema | Solución |
| :--- | :--- |
| `docker: permission denied` en la etapa Deploy | El contenedor de Jenkins se ejecuta como `root` (ver `docker-compose.yml`) para poder usar `/var/run/docker.sock`. |
| Puerto 8080 o 5000 ocupado | Cambiar el puerto del host en `docker-compose.yml` o en `APP_PORT` del `Jenkinsfile`. |
| `python3: not found` | Reconstruir la imagen: `docker compose -f jenkins/docker-compose.yml up -d --build`. |
