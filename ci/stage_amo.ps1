# Run on the development PC. Only the tested Linux artifact goes to Jenkins.
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{40}$')][string]$Commit)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$repo = 'merlinhalliday/AMO'
$gh = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (!$gh) { $gh = "$env:ProgramFiles\GitHub CLI\gh.exe" }
if ((& $gh api user --jq .login) -ne 'merlinhalliday') { throw 'Check the GitHub CLI account' }
if ((& $gh repo view $repo --json visibility --jq .visibility) -ne 'PRIVATE') { throw 'Check AMO visibility' }

$run = & $gh run list --repo $repo --workflow test.yml --branch main --event push --commit $Commit --limit 1 --json databaseId,conclusion,headSha --jq '.[0]' | ConvertFrom-Json
if ($run.headSha -ne $Commit -or $run.conclusion -ne 'success') { throw 'No passing AMO push for that revision' }
$folder = Join-Path $env:TEMP ("amo-" + [guid]::NewGuid())
& $gh run download $run.databaseId --repo $repo --name amo-linux-x64 --dir $folder
$file = Join-Path $folder 'amo-linux-x64.tar.gz'
$hash = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
$dest = "/srv/profile-private/amo/$hash.tar.gz"
$sshOptions = @('-o', 'BatchMode=yes', '-o', 'ClearAllForwardings=yes')
scp @sshOptions $file "merlin:$dest.part"
if ($LASTEXITCODE) { throw 'Package transfer failed' }
ssh @sshOptions merlin "echo '$hash  $dest.part' | sha256sum -c - && chown root:buildagent $dest.part && chmod 0640 $dest.part && mv -f $dest.part $dest"
if ($LASTEXITCODE) { throw 'Remote verification failed' }
Remove-Item -LiteralPath $file
Remove-Item -LiteralPath $folder

$path = Join-Path $PSScriptRoot '../projects.json'
$manifest = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json -AsHashtable
$manifest['amo'] = [ordered]@{ repository = $repo; commit = $Commit; sha256 = $hash }
$json = ($manifest | ConvertTo-Json -Depth 4).Replace("`r`n", "`n")
[IO.File]::WriteAllText($path, $json + "`n")
Write-Host "Review projects.json and open a website PR for $Commit"
