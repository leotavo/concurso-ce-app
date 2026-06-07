# serve.ps1 — sobe um servidor estático local para abrir o app via http (habilita fetch dos .json).
# Uso:  ./serve.ps1   (depois abra http://localhost:8000/ no navegador)
# Alternativa sem servidor: basta dar duplo clique em index.html (usa data/seed.js).
param([int]$Port = 8000)
Set-Location -Path $PSScriptRoot
Write-Host "Servindo $PSScriptRoot em http://localhost:$Port/  (Ctrl+C para parar)"
python -m http.server $Port
