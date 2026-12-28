# Windows-only decoder. Return little-endian width, height, and padded BGR24.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$stream=[IO.MemoryStream]::new()
[Console]::OpenStandardInput().CopyTo($stream)
if ($stream.Length -gt 16777216) {throw 'invalid size'}
$stream.Position=0
$im=[Drawing.Image]::FromStream($stream,$false,$true)
try {
  $w=$im.Width
  $h=$im.Height
  if ($w -lt 960 -or $h -lt 535 -or $w*$h -gt 26000000) {throw 'invalid dimensions'}
  $fmt=[Drawing.Imaging.PixelFormat]::Format24bppRgb
  $bmp=[Drawing.Bitmap]::new($w,$h,$fmt)
  $g=[Drawing.Graphics]::FromImage($bmp)
  try {
    $g.DrawImageUnscaled($im,0,0)
    $rect=[Drawing.Rectangle]::new(0,0,$w,$h)
    $data=$bmp.LockBits($rect,[Drawing.Imaging.ImageLockMode]::ReadOnly,$fmt)
    try {
      if($data.Stride -le 0){throw 'invalid orientation'}
      $buf=[byte[]]::new($data.Stride*$h)
      [Runtime.InteropServices.Marshal]::Copy($data.Scan0,$buf,0,$buf.Length)
      $out=[Console]::OpenStandardOutput()
      $out.Write([BitConverter]::GetBytes([int]$w),0,4)
      $out.Write([BitConverter]::GetBytes([int]$h),0,4)
      $out.Write($buf,0,$buf.Length)
      $out.Flush()
    } finally {$bmp.UnlockBits($data)}
  } finally {$g.Dispose();$bmp.Dispose()}
} finally {$im.Dispose();$stream.Dispose()}
