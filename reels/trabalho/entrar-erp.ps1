# Entra no ERP 4Core e guarda o token de acesso para os scripts de marketing.
# A senha é digitada só na janela do Windows: não aparece na tela nem no chat,
# e não fica gravada. O que fica salvo é o token, que expira sozinho.
$cred = Get-Credential -Message "Login do ERP 4Core (e-mail e senha)"
if (-not $cred) { Write-Host "Cancelado."; exit 1 }
$corpo = @{ username = $cred.UserName; password = $cred.GetNetworkCredential().Password }
try {
    $r = Invoke-RestMethod -Method Post -Uri "https://4core-backend.vercel.app/auth/login" `
        -ContentType "application/x-www-form-urlencoded" -Body $corpo
} catch {
    Write-Host "Login recusado: $($_.Exception.Message)"; exit 1
}
$destino = Join-Path $HOME ".claude\db\.erp_token"
New-Item -ItemType Directory -Force (Split-Path $destino) | Out-Null
Set-Content -Path $destino -Value $r.access_token -NoNewline -Encoding ascii
Write-Host "Pronto: token salvo. Pode voltar para o Claude."
