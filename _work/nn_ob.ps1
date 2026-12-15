$ErrorActionPreference = "Continue"
$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"

Write-Output "=== get_login_info (带 token) ==="
$r1 = & curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_login_info" 2>&1
Write-Output ("  " + $r1)

Write-Output ""
Write-Output "=== get_group_list ==="
$r2 = & curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_group_list" 2>&1
$j = $r2 | ConvertFrom-Json -ErrorAction SilentlyContinue
if ($j -and $j.data) {
    foreach ($g in $j.data) { Write-Output ("  " + $g.group_id + "  " + $g.group_name) }
} else { Write-Output ("  " + $r2) }

Write-Output ""
Write-Output "=== get_status ==="
$r3 = & curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_status" 2>&1
Write-Output ("  " + $r3)
