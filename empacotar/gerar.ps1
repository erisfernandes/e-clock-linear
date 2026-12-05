# Gera o e-clock para distribuir. O mesmo script roda no computador e no GitHub (gerar.yml).
#
#   .\empacotar\gerar.ps1         dist\e-clock\e-clock.exe e dist\e-clock-x.y.z-exe.zip
#   .\empacotar\gerar.ps1 -Msix -NomePacote "<Identity/Name>" -Editor "<Identity/Publisher>" -EditorNome "<PublisherDisplayName>"
#                                 + dist\e-clock-x.y.z.msix (para a Microsoft Store)
#   -AssinarTeste junto com -Msix assina com um certificado de teste, para instalar no proprio
#   computador antes de mandar para a Store (a Store assina sozinha na publicacao).
#
# Texto sem acento: o PowerShell 5 do Windows le .ps1 sem BOM como ANSI.
param(
    [switch]$Msix,
    [string]$NomePacote = "e-clock",
    [string]$Editor = "CN=e-clock Teste",
    [string]$EditorNome = "Spheris",
    [switch]$AssinarTeste
)
$ErrorActionPreference = "Stop"
$Raiz = Split-Path -Parent $PSScriptRoot
Set-Location $Raiz
$Build = Join-Path $Raiz ".build"
$Dist = Join-Path $Raiz "dist"
New-Item -ItemType Directory -Force $Build, $Dist | Out-Null

function Passo($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }

$Versao = (Select-String -Path "eclock\__init__.py" -Pattern '^__version__ = "([\d.]+)"').Matches[0].Groups[1].Value
$Versao4 = (@($Versao.Split(".") + @("0", "0", "0", "0"))[0..3] -join ".")
Write-Host "e-clock $Versao"

Passo "Bibliotecas de compilacao"
python -m pip install -r "empacotar\requisitos-build.txt" --quiet --disable-pip-version-check
if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar as bibliotecas." }

Passo "Icones"
python "loja\artes.py" --msix (Join-Path $Build "Assets")
if ($LASTEXITCODE -ne 0) { throw "Falha ao gerar os icones." }

Passo "Executavel (PyInstaller)"
$ico = Join-Path $Raiz "eclock\icone.ico"
python -m PyInstaller --noconfirm --clean --onedir --noconsole --name e-clock --icon $ico --add-data "$ico;eclock" `
    --distpath $Dist --workpath (Join-Path $Build "pyinstaller") --specpath $Build run.py
if ($LASTEXITCODE -ne 0) { throw "O PyInstaller falhou." }
$zipExe = Join-Path $Dist "e-clock-$Versao-exe.zip"
if (Test-Path $zipExe) { Remove-Item -LiteralPath $zipExe }
Compress-Archive -Path (Join-Path $Dist "e-clock") -DestinationPath $zipExe
Write-Host "Pronto: dist\e-clock\e-clock.exe e dist\e-clock-$Versao-exe.zip"

if ($Msix) {
    Passo "Pacote MSIX"
    $sdk = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\makeappx.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -First 1
    if (-not $sdk) {
        # Sem o Windows SDK: pacote oficial de ferramentas do NuGet, sem instalar nada.
        $pastaSdk = Join-Path $Build "sdk"
        $sdk = Get-ChildItem "$pastaSdk\bin\*\x64\makeappx.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $sdk) {
            $zip = Join-Path $Build "sdk.zip"
            Invoke-WebRequest "https://www.nuget.org/api/v2/package/Microsoft.Windows.SDK.BuildTools" -OutFile $zip
            Expand-Archive $zip -DestinationPath $pastaSdk -Force
            Remove-Item -LiteralPath $zip
            $sdk = Get-ChildItem "$pastaSdk\bin\*\x64\makeappx.exe" | Sort-Object FullName -Descending | Select-Object -First 1
        }
        if (-not $sdk) { throw "Nao achei o makeappx." }
    }
    $makeappx = $sdk.FullName
    $signtool = Join-Path $sdk.DirectoryName "signtool.exe"
    $makepri = Join-Path $sdk.DirectoryName "makepri.exe"

    $pasta = Join-Path $Build "msix"
    if (Test-Path $pasta) { Remove-Item -Recurse -Force $pasta }
    Copy-Item -Recurse (Join-Path $Dist "e-clock") $pasta
    Copy-Item -Recurse (Join-Path $Build "Assets") (Join-Path $pasta "Assets")
    $m = Get-Content -Raw -Encoding UTF8 "empacotar\AppxManifest.xml"
    $m = $m.Replace('$NOME_PACOTE$', $NomePacote).Replace('$EDITOR_NOME$', $EditorNome).Replace('$EDITOR$', $Editor).Replace('$VERSAO$', $Versao4)
    [IO.File]::WriteAllText((Join-Path $pasta "AppxManifest.xml"), $m, (New-Object Text.UTF8Encoding $false))

    if (Test-Path $makepri) {
        # resources.pri: o Windows escolhe o icone certo para cada escala de tela
        $cfg = Join-Path $Build "priconfig.xml"
        & $makepri createconfig /cf $cfg /dq en-US /pv 10.0.0 /o | Out-Null
        & $makepri new /pr $pasta /cf $cfg /mn (Join-Path $pasta "AppxManifest.xml") /of (Join-Path $pasta "resources.pri") /o | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "O makepri falhou." }
    }

    $saida = Join-Path $Dist "e-clock-$Versao.msix"
    & $makeappx pack /o /d $pasta /p $saida
    if ($LASTEXITCODE -ne 0) { throw "O makeappx falhou." }
    Write-Host "Pronto: dist\e-clock-$Versao.msix"

    if ($AssinarTeste) {
        Passo "Assinando com certificado de teste"
        $pfx = Join-Path $Build "teste.pfx"
        $senha = ConvertTo-SecureString -String "eclock" -Force -AsPlainText
        if (-not (Test-Path $pfx)) {
            $c = New-SelfSignedCertificate -Type Custom -Subject $Editor -KeyUsage DigitalSignature `
                -FriendlyName "e-clock teste" -CertStoreLocation "Cert:\CurrentUser\My" `
                -TextExtension @("2.5.29.37={text}1.3.6.1.5.5.7.3.3", "2.5.29.19={text}")
            Export-PfxCertificate -Cert $c -FilePath $pfx -Password $senha | Out-Null
            Export-Certificate -Cert $c -FilePath (Join-Path $Dist "e-clock-teste.cer") | Out-Null
        }
        & $signtool sign /fd SHA256 /a /f $pfx /p "eclock" $saida
        if ($LASTEXITCODE -ne 0) { throw "A assinatura falhou." }
        Write-Host "Para instalar: importe dist\e-clock-teste.cer em 'Pessoas Confiaveis' do computador local e abra o .msix."
    }
}
