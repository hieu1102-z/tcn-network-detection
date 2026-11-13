<#
.SYNOPSIS
Install the project's pinned PyTorch build into its existing .venv.
.EXAMPLE
.\scripts\install_pytorch.ps1 -Compute cu128
.EXAMPLE
.\scripts\install_pytorch.ps1 -Compute cpu
#>
param(
    [ValidateSet('cu128', 'cpu')]
    [string]$Compute = 'cu128'
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonPath -PathType Leaf)) {
    throw "Missing virtual environment Python: $pythonPath"
}
$reportDirectory = Join-Path $projectRoot 'private/note'
New-Item -ItemType Directory -Path $reportDirectory -Force | Out-Null
$report = Join-Path $reportDirectory ('pytorch-install-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.json')
$indexUrl = "https://download.pytorch.org/whl/$Compute"
$torchVersion = "2.11.0+$Compute"
Write-Host "Installing torch==$torchVersion into $pythonPath"
& $pythonPath -m pip install "torch==$torchVersion" --index-url $indexUrl --no-cache-dir --report $report
if ($LASTEXITCODE -ne 0) {
    throw "PyTorch installation failed (exit $LASTEXITCODE)."
}

$verification = @'
import json
import sys
import torch

expected = sys.argv[1]
assert torch.__version__ == '2.11.0+' + expected, torch.__version__
if expected != 'cpu' and not torch.cuda.is_available():
    raise RuntimeError('CUDA wheel installed, but CUDA is unavailable. Check NVIDIA driver/GPU.')
device = torch.device('cuda' if expected != 'cpu' else 'cpu')
x = torch.randn(2, 16, 16, device=device, requires_grad=True)
conv = torch.nn.Conv1d(16, 32, 3).to(device)
loss = conv(x).square().mean()
loss.backward()
assert torch.isfinite(loss) and torch.isfinite(x.grad).all()
if device.type == 'cuda':
    torch.cuda.synchronize()
print(json.dumps({
    'python': sys.executable,
    'torch': str(torch.__version__),
    'cuda_runtime': torch.version.cuda,
    'cuda_available': torch.cuda.is_available(),
    'device': str(device),
    'gpu': torch.cuda.get_device_name(0) if device.type == 'cuda' else None,
    'conv_forward_backward': 'PASS',
}, indent=2))
'@
& $pythonPath -X utf8 -c $verification $Compute
if ($LASTEXITCODE -ne 0) {
    throw "PyTorch installed, but runtime verification failed (exit $LASTEXITCODE)."
}
Write-Host "Installation report: $report"
Write-Host 'Restart the notebook kernel before importing torch.'
