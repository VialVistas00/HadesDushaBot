$ErrorActionPreference='Stop'
[Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('zh-Hans-CN'))
if(!$engine){throw 'zh OCR unavailable'}
$method=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetGenericArguments().Count -eq 1} | Select-Object -First 1
function Resolve-AsyncResult($op,[Type]$type) {
 $task=$method.MakeGenericMethod($type).Invoke($null,@($op))
 $task.GetAwaiter().GetResult()
}
while($null -ne ($line=[Console]::ReadLine())){
 try{
  $bytes=[Convert]::FromBase64String($line)
  $mem=[IO.MemoryStream]::new($bytes)
  $inputStream=[System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($mem)
  $decoder=Resolve-AsyncResult ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($inputStream)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $bmp=Resolve-AsyncResult ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $result=Resolve-AsyncResult ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
  $rows=@(foreach($row in $result.Lines){if($row.Words.Count){@{x=$row.Words[0].BoundingRect.X;y=$row.Words[0].BoundingRect.Y;t=$row.Text}}})
  [Console]::WriteLine((ConvertTo-Json -InputObject $rows -Compress))
  $bmp.Dispose();$inputStream.Dispose();$mem.Dispose()
 }catch{[Console]::WriteLine('null')}
}
