# Imagen personalizada de Jenkins para el Proyecto Parcial (Grupo D).
# Basada en Jenkins LTS e incluye: Python 3 (Build/Test), Docker CLI (Deploy)
# y los plugins listados en plugins.txt preinstalados.
FROM jenkins/jenkins:lts-jdk21

USER root

# Python 3 + venv para construir y probar la aplicación.
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv python3-pip ca-certificates curl gnupg lsb-release \
    && rm -rf /var/lib/apt/lists/*

# Docker CLI (el demonio es el del host, compartido mediante /var/run/docker.sock).
RUN install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $(lsb_release -cs) stable" \
       > /etc/apt/sources.list.d/docker.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends docker-ce-cli docker-buildx-plugin \
    && rm -rf /var/lib/apt/lists/*

USER jenkins

# Instalación automática de plugins.
COPY --chown=jenkins:jenkins plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
