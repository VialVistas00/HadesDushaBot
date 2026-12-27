$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]| Out-Null
[Windows.Storage.Streams.IRandomAccessStream, Windows.Storage.Streams, ContentType=WindowsRuntime]| Out-Null
[Windows.Storage.Streams.IRandomAccessStreamWithContentType, Windows.Storage.Streams, ContentType=WindowsRuntime]| Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime]| Out-Null
[Windows.Graphics.Imaging.SoftwareBitmap, Windows.Foundation, ContentType=WindowsRuntime]| Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]| Out-Null
[Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType=WindowsRuntime]| Out-Null
$AsTask=([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Await-Result($asyncOperation,$resultType) {
 $asTask=$script:AsTask.MakeGenericMethod($resultType)
 $task=$asTask.Invoke($null,@($asyncOperation))
 $task.Wait() | Out-Null
 return $task.Result
}
$engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$root='qq-bridge/state/materials/ocr'
$items=Get-ChildItem -LiteralPath $root -File -Filter *.png | Sort-Object Name
foreach($img in $items) {
 $outFile=$img.FullName+'.json'
 if(Test-Path -LiteralPath $outFile){continue}
 $file=Await-Result ([Windows.Storage.StorageFile]::GetFileFromPathAsync($img.FullName)) ([Windows.Storage.StorageFile])
 $stream=Await-Result ($file.OpenReadAsync()) ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])
 $decoder=Await-Result ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
 $bitmap=Await-Result ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
 $res=Await-Result ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
 $lines=@(foreach($line in $res.Lines){
  $wp=$line.Words
  [PSCustomObject]@{t=$line.Text;x=$wp[0].BoundingRect.X;y=$wp[0].BoundingRect.Y;h=$wp[0].BoundingRect.Height;right=($wp[-1].BoundingRect.X+$wp[-1].BoundingRect.Width)}
 })
 $bitmap.Dispose()
 $stream.Dispose()
 ConvertTo-Json -Depth 3 -InputObject $lines | Set-Content -LiteralPath $outFile -Encoding UTF8
 Write-Host $img.Name $lines.Count
}
