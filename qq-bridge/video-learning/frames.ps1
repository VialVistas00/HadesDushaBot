$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$s=[Console]::In.ReadToEnd()|ConvertFrom-Json
$n=$s.cols*$s.rows
$b=[Drawing.Bitmap]::new(960,810)
$g=[Drawing.Graphics]::FromImage($b)
$j=0
foreach($i in $s.ids){
 $k=[string][int][math]::Floor($i/$n)
 $m=[IO.MemoryStream]::new([Convert]::FromBase64String($s.images.$k))
 $a=[Drawing.Image]::FromStream($m)
 $w=[int]($a.Width/$s.cols)
 $h=[int]($a.Height/$s.rows)
 $dst=[Drawing.Rectangle]::new(($j%2)*480,[int][math]::Floor($j/2)*270,480,270)
 $g.DrawImage($a,$dst,($i%$s.cols)*$w,[int][math]::Floor(($i%$n)/$s.cols)*$h,$w,$h,[Drawing.GraphicsUnit]::Pixel)
 $a.Dispose();$m.Dispose();$j++
}
$out=[IO.MemoryStream]::new()
$b.Save($out,[Drawing.Imaging.ImageFormat]::Png)
[Console]::WriteLine([Convert]::ToBase64String($out.ToArray()))
