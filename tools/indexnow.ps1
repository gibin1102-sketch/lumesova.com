# Tell Bing, Yandex, Seznam, Naver and Yep (IndexNow) that the site's pages changed.
# Run after a deploy:  .\tools\indexnow.ps1      (publish.ps1 calls it automatically)
# The key is public by design: it is also served at https://lumesova.com/<key>.txt
Set-Location (Split-Path $PSScriptRoot -Parent)
$key = (Get-Content tools\indexnow.key -Raw).Trim()
$urls = ([xml](Get-Content sitemap.xml -Raw)).urlset.url | ForEach-Object { $_.loc }
$body = @{
  host        = "lumesova.com"
  key         = $key
  keyLocation = "https://lumesova.com/$key.txt"
  urlList     = @($urls)
} | ConvertTo-Json
try {
  $r = Invoke-WebRequest -Method Post -Uri "https://api.indexnow.org/indexnow" -ContentType "application/json; charset=utf-8" -Body $body -UseBasicParsing
  Write-Host "IndexNow: submitted $($urls.Count) URLs (HTTP $($r.StatusCode))."
} catch {
  Write-Host "IndexNow: $($_.Exception.Message)"
}
