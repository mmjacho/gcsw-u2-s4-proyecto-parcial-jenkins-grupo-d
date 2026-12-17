<#
.SYNOPSIS
    Detecta la URL HTTPS pública del túnel Cloudflare y configura/actualiza automáticamente
    el Webhook en el repositorio de GitHub apuntando a /github-webhook/ de Jenkins.
#>

param(
    [string]$Repo = "mmjacho/gcsw-u2-s4-proyecto-parcial-jenkins-grupo-d",
    [string]$TunnelContainer = "gcsw-webhook-tunnel"
)

$ErrorActionPreference = "Stop"

Write-Host ">>> Buscando URL HTTPS pública más reciente en los logs del contenedor '$TunnelContainer'..." -ForegroundColor Cyan
$logs = docker logs --tail 100 $TunnelContainer 2>&1 | Out-String
$matches = [regex]::Matches($logs, "https://[a-z0-9-]+\.trycloudflare\.com")

if ($matches.Count -eq 0) {
    Write-Error "No se encontró aún la URL de Cloudflare Tunnel. Espere unos segundos y ejecute nuevamente."
    exit 1
}

$publicBaseUrl = $matches[$matches.Count - 1].Value
$webhookUrl = "$publicBaseUrl/github-webhook/"

Write-Host ">>> URL pública de Jenkins : $publicBaseUrl" -ForegroundColor Green
Write-Host ">>> Endpoint del Webhook   : $webhookUrl" -ForegroundColor Green

# Verificar si ya existe un webhook de Cloudflare Tunnel (sin tocar webhooks de otros integrantes como ngrok)
$existingHooks = gh api "repos/$Repo/hooks" | ConvertFrom-Json
$jenkinsHook = $existingHooks | Where-Object { $_.config.url -like "*trycloudflare.com/github-webhook/" } | Select-Object -First 1

$payload = @{
    name   = "web"
    active = $true
    events = @("push")
    config = @{
        url          = $webhookUrl
        content_type = "json"
        insecure_ssl = "0"
    }
} | ConvertTo-Json -Depth 5

if ($jenkinsHook) {
    Write-Host ">>> Actualizando Webhook existente (ID: $($jenkinsHook.id))..." -ForegroundColor Yellow
    $payload | gh api -X PATCH "repos/$Repo/hooks/$($jenkinsHook.id)" --input - | Out-Null
    Write-Host ">>> Webhook actualizado correctamente en GitHub." -ForegroundColor Green
} else {
    Write-Host ">>> Creando nuevo Webhook en GitHub..." -ForegroundColor Yellow
    $payload | gh api -X POST "repos/$Repo/hooks" --input - | Out-Null
    Write-Host ">>> Webhook creado correctamente en GitHub." -ForegroundColor Green
}
