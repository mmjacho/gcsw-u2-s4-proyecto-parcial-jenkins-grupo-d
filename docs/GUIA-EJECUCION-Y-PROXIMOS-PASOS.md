# Guía de ejecución y próximos pasos

Este documento tiene dos partes:

- **Parte A:** cómo ejecutar el proyecto desde cero (cualquier integrante).
- **Parte B:** lo que falta hacer, en orden, para completar los puntos 2, 3 y 4 del proyecto.

---

## Parte A — Cómo ejecutar el proyecto

### A.1 Requisitos

- **Docker Desktop** instalado y **abierto** (el ícono de la ballena debe estar en verde / "Engine running").
- **Git** instalado.
- (Opcional) **Python 3.12+** si se quieren correr las pruebas sin Jenkins.

### A.2 Clonar el repositorio

```powershell
git clone https://github.com/mmjacho/gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d.git
cd gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d
```

> ⚠️ **Todos los comandos se ejecutan desde la carpeta raíz del repositorio** (`gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d`).
> Si se ejecutan desde la carpeta de arriba aparece el error: `open ...\jenkins\docker-compose.yml: El sistema no puede encontrar la ruta especificada`.

### A.3 Levantar Jenkins

```powershell
docker compose -f jenkins/docker-compose.yml up -d --build
```

- La primera vez tarda varios minutos (descarga la imagen de Jenkins e instala Python, Docker CLI y los plugins).
- En Docker Desktop aparece en **Containers** como el grupo **`jenkins`** → contenedor **`jenkins-grupo-d`**.

### A.4 Primer ingreso a Jenkins (solo la primera vez)

1. Obtener la contraseña inicial:
   ```powershell
   docker exec jenkins-grupo-d cat /var/jenkins_home/secrets/initialAdminPassword
   ```
2. Abrir <http://localhost:8080> y pegar la contraseña.
3. Elegir **Install suggested plugins**.
4. Crear el usuario administrador y aceptar la URL `http://localhost:8080/`.
5. 📸 Tomar capturas de cada pantalla y guardarlas en `docs/capturas/`.

### A.5 Crear el job del pipeline

1. **Nueva tarea** → nombre `pipeline-grupo-d` → tipo **Pipeline** → **OK**.
2. Sección **Pipeline**:
   - *Definition*: `Pipeline script from SCM`
   - *SCM*: `Git`
   - *Repository URL*: `https://github.com/mmjacho/gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d.git`
   - *Branch Specifier*: `*/main`
   - *Script Path*: `Jenkinsfile`
3. **Guardar** → **Construir ahora**.
4. Revisar la ejecución en **Stage View** (Checkout → Build → Test → Deploy) y en **Console Output**.
5. Comprobar la aplicación desplegada:
   - <http://localhost:5000/health> → `{"estado": "ok", ...}`
   - <http://localhost:5000/api/sumar?a=2&b=3> → `{"resultado": 5.0, ...}`

> El job lee la rama **`main`**: el `Jenkinsfile` tiene que estar en `main` (ver Parte B, paso B.1).

### A.6 Comandos útiles

| Acción | Comando |
| :--- | :--- |
| Ver contenedores | `docker ps` |
| Ver logs de Jenkins | `docker logs -f jenkins-grupo-d` |
| Detener Jenkins (conserva la configuración) | `docker compose -f jenkins/docker-compose.yml down` |
| Volver a iniciarlo | `docker compose -f jenkins/docker-compose.yml up -d` |
| Borrar Jenkins **y toda su configuración** | `docker compose -f jenkins/docker-compose.yml down -v` |
| Detener la app desplegada | `docker rm -f calculadora-grupo-d` |

### A.7 Correr las pruebas sin Jenkins (opcional)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest tests -v
```

---

## Parte B — Próximos pasos (lo que sigue)

### ✅ Punto 1 — Configuración inicial (HECHO, rama `feature/luisvera`)

Jenkins con plugins (`jenkins/`), código fuente (`src/`), pruebas (`tests/`), `Dockerfile` y `Jenkinsfile`.
Detalle en [`01-configuracion-inicial.md`](01-configuracion-inicial.md).

### B.1 Llevar el punto 1 a `main`

1. Subir la rama:
   ```powershell
   git push -u origin feature/luisvera
   ```
2. En GitHub abrir un **Pull Request** `feature/luisvera` → `main`, revisarlo y hacer **Merge**.
3. Los demás integrantes actualizan su copia:
   ```powershell
   git checkout main
   git pull
   ```
4. Cada integrante trabaja su parte en una rama propia que parta de `main` (`feature/<nombre>`), igual que esta.

### B.2 Completar la Parte A en Jenkins

Primer ingreso, creación del job y primera ejecución con **Construir ahora** (pasos A.4 y A.5), con capturas.

### B.3 Punto 2 — Creación del pipeline (`Jenkinsfile`)

El `Jenkinsfile` ya tiene **Build**, **Test** y **Deploy** funcionando. Mejoras sugeridas:

- Agregar al final de **Deploy** (o en una etapa `Verify`) una comprobación de salud:
  ```groovy
  sh 'sleep 5 && docker exec ${CONTAINER_NAME} python -c "import urllib.request; urllib.request.urlopen(\'http://localhost:5000/health\')"'
  ```
- Revisar que la pestaña **Test Result** de Jenkins muestre las 11 pruebas.
- 📸 Capturas: Stage View en verde, Console Output, Test Result y la app respondiendo en el navegador.

### B.4 Punto 3 — Automatización

**a) Webhook de GitHub (disparo automático por commit)**

Como Jenkins corre en `localhost`, GitHub no puede llegar a él directamente. Hay que exponerlo con un túnel:

1. Instalar y abrir un túnel (por ejemplo **ngrok**):
   ```powershell
   ngrok http 8080
   ```
   Copiar la URL pública (`https://xxxx.ngrok-free.app`).
2. En Jenkins → **Administrar Jenkins → System → Jenkins URL**: poner la URL de ngrok.
3. En el job `pipeline-grupo-d` → **Configurar → Triggers** → marcar **GitHub hook trigger for GITScm polling**.
4. En el `Jenkinsfile`, dentro de `pipeline { ... }`, agregar:
   ```groovy
   triggers { githubPush() }
   ```
5. En GitHub → repositorio → **Settings → Webhooks → Add webhook** (lo hace el dueño del repositorio, `mmjacho`):
   - *Payload URL*: `https://xxxx.ngrok-free.app/github-webhook/` (con la barra final)
   - *Content type*: `application/json`
   - *Events*: **Just the push event**
6. Hacer un commit de prueba en `main` y verificar que Jenkins arranca solo.
7. 📸 Capturas: webhook con ✔ verde en GitHub ("Recent Deliveries") y el build iniciado por *"Started by GitHub push"*.

> La URL gratuita de ngrok cambia cada vez que se reinicia: si cambia, hay que actualizarla en Jenkins y en el webhook.

**b) Notificaciones por correo**

1. Crear una **contraseña de aplicación** en la cuenta de Gmail del grupo (Cuenta de Google → Seguridad → Verificación en 2 pasos → Contraseñas de aplicaciones).
2. En Jenkins → **Administrar Jenkins → System → Extended E-mail Notification**:
   - SMTP server: `smtp.gmail.com`, puerto `465`, **Use SSL**.
   - Credentials: agregar usuario (correo) + contraseña de aplicación.
   - Repetir lo mismo en la sección **E-mail Notification** y probar con *Test configuration*.
3. En el `Jenkinsfile`, en el bloque `post`, reemplazar los `echo` por:
   ```groovy
   success {
       emailext subject: "✅ ${env.JOB_NAME} #${env.BUILD_NUMBER} exitoso",
                body: "Pipeline exitoso. Detalles: ${env.BUILD_URL}",
                to: 'correo-del-grupo@gmail.com'
   }
   failure {
       emailext subject: "❌ ${env.JOB_NAME} #${env.BUILD_NUMBER} falló",
                body: "El pipeline falló. Revisar: ${env.BUILD_URL}console",
                to: 'correo-del-grupo@gmail.com'
   }
   ```
4. 📸 Capturas: configuración SMTP y el correo recibido.

> ⚠️ Nunca subir contraseñas al repositorio: se guardan solo como **Credentials** de Jenkins.

### B.5 Punto 4 — Documentación y video

1. **Manual de operaciones:** completar `docs/` con las capturas de `docs/capturas/` (instalación, job, ejecución, webhook, correo).
2. **Video en YouTube** (mostrar en orden):
   1. Jenkins y sus plugins instalados.
   2. Estructura del repositorio (`src/`, `tests/`, `Jenkinsfile`, `Dockerfile`).
   3. Webhook configurado en GitHub.
   4. Un commit → Jenkins arranca solo.
   5. Build, Test y Deploy en verde + app funcionando en `localhost:5000`.
   6. Correo de notificación recibido.
   - Pegar el enlace en el `README.md` (sección *Video de Entrega*).
3. **Informe técnico PDF (3–5 páginas)** en `docs/`:
   - Arquitectura del pipeline con capturas.
   - Herramientas y versiones exactas (`docker --version`, versión de Jenkins en el pie de página, Python, Flask, pytest).
   - Problemas encontrados y soluciones (por ejemplo: comando ejecutado fuera de la carpeta del repositorio, Jenkins en localhost inaccesible para GitHub → ngrok).
   - Enlace al video.
4. Actualizar la tabla **Entregables y Estado de Avance** del `README.md`.

### Checklist final

- [x] Jenkins instalado con plugins (punto 1)
- [x] Código fuente, pruebas, `Dockerfile` y `Jenkinsfile` (punto 1)
- [ ] Punto 1 fusionado en `main`
- [ ] Job creado y primera ejecución exitosa
- [ ] Verificación de salud en el pipeline (punto 2)
- [ ] Webhook funcionando (punto 3)
- [ ] Notificaciones por correo (punto 3)
- [ ] Capturas en `docs/capturas/`
- [ ] Video en YouTube y enlace en el README
- [ ] Informe técnico PDF en `docs/`
