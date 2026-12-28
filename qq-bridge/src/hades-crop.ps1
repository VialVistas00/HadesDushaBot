# Input and output stay in anonymous pipes. Keep only RGB pixels, strip metadata.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$stream=New-Object System.IO.MemoryStream
[Console]::OpenStandardInput().CopyTo($stream)
$stream.Position=0
$im=[Drawing.Image]::FromStream($stream,$false,$true)
try {
 if ($im.Width -lt 480 -or $im.Height -lt 270 -or $im.Width*$im.Height -gt 26000000) {throw 'invalid dimensions'}
 function Write-View([double]$x,[double]$y,[double]$w,[double]$h,[int]$mx) {
  $sw=[int]($w*$im.Width)
  $sh=[int]($h*$im.Height)
  $ratio=[Math]::Min(1.0,($mx/[Math]::Max($sw,$sh)))
  $bmp=[Drawing.Bitmap]::new([int]($sw*$ratio),[int]($sh*$ratio))
  $g=[Drawing.Graphics]::FromImage($bmp)
  $ms=[IO.MemoryStream]::new()
  try {
   $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
   $g.DrawImage($im,[Drawing.Rectangle]::new(0,0,$bmp.Width,$bmp.Height),[int]($x*$im.Width),[int]($y*$im.Height),$sw,$sh,[Drawing.GraphicsUnit]::Pixel)
   $bmp.Save($ms,[Drawing.Imaging.ImageFormat]::Png)
   [Console]::WriteLine([Convert]::ToBase64String($ms.ToArray()))
  } finally {$ms.Dispose();$g.Dispose();$bmp.Dispose()}
 }
 Write-View 0 0 1 1 1152
 Write-View .60 0 .40 .56 704
 Write-View .68 .125 .32 .30 764
 # Hades II action panel stays on the right in ultrawide screenshots.
 $scale=[Math]::Min($im.Width/1920,$im.Height/1080)
 $cw=435*$scale/$im.Width
 $ch=205*$scale/$im.Height
 $dy=([Math]::Max(0,($im.Height-1080*$scale)/2)+120*$scale)/$im.Height
 Write-View (1-$cw) $dy $cw $ch 720
} finally {$im.Dispose();$stream.Dispose()}
