# Picture of a whole Studio window without bringing it to the front. Used by "studio.mjs shot --fenster".
param([string]$Name,[string]$File)
Add-Type -ReferencedAssemblies System.Drawing @"
using System;using System.Drawing;using System.Runtime.InteropServices;
public class Win{
 [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h,IntPtr dc,uint f);
 [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h,out R r);
 [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 struct R{public int L,T,Rr,B;}
 public static void Shot(IntPtr h,string f){R r;GetWindowRect(h,out r);using(var b=new Bitmap(r.Rr-r.L,r.B-r.T)){using(var g=Graphics.FromImage(b)){var d=g.GetHdc();PrintWindow(h,d,2);g.ReleaseHdc(d);}b.Save(f,System.Drawing.Imaging.ImageFormat.Png);}}
}
"@
[void][Win]::SetProcessDPIAware()
$w=@(Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -match ('(^|\\)' + [regex]::Escape($Name) + '( |$)') })
if($w.Count -ne 1){ Write-Output "STOP: $($w.Count) Studio-Fenster mit dem Titel '$Name'"; exit 1 }
if([Win]::IsIconic($w[0].MainWindowHandle)){ Write-Output 'STOP: Das Studio-Fenster ist minimiert'; exit 1 }
[Win]::Shot($w[0].MainWindowHandle,$File)
Write-Output $File
