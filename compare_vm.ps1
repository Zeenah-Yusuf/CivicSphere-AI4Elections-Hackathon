$key = "$env:USERPROFILE\.ssh\id_ed25519"
$remote = ssh -i $key ubuntu@92.5.39.164 "cd ~/apps/civicsphere && find app scripts -name '*.py' -not -path '*/__pycache__/*' -exec sha256sum {} +"
$r = @{}
foreach ($l in $remote) {
  $p = $l -split '\s+', 2
  if ($p.Count -eq 2) { $r[$p[1].Trim()] = $p[0] }
}
"VM files found: $($r.Count)"
$diffs = 0
Get-ChildItem app, scripts -Recurse -Filter *.py | Where-Object { $_.FullName -notmatch '__pycache__' } | ForEach-Object {
  $rel = (Resolve-Path -Relative $_.FullName).TrimStart('.', '\').Replace('\', '/')
  $h = (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower()
  if (-not $r.ContainsKey($rel)) { "LAPTOP ONLY  $rel"; $diffs++ }
  elseif ($r[$rel] -ne $h) { "DIFFERENT    $rel"; $diffs++ }
}
foreach ($k in $r.Keys) { if (-not (Test-Path $k)) { "VM ONLY      $k"; $diffs++ } }
"Differences: $diffs"
