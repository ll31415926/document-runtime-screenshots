param(
    [switch]$List,
    [string]$Out,
    [string]$Hwnd,
    [int]$ProcessId,
    [string]$Title,
    [switch]$ConfirmedTarget
)

$ErrorActionPreference = "Stop"

Add-Type @"
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

public static class WindowCaptureNative {
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);

    [DllImport("user32.dll")]
    public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);

    [DllImport("user32.dll")]
    public static extern bool IsWindowVisible(IntPtr hWnd);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern int GetWindowTextLength(IntPtr hWnd);

    [DllImport("user32.dll")]
    public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool PrintWindow(IntPtr hwnd, IntPtr hdcBlt, uint nFlags);

    [StructLayout(LayoutKind.Sequential)]
    public struct RECT {
        public int Left;
        public int Top;
        public int Right;
        public int Bottom;
    }
}
"@

Add-Type -AssemblyName System.Drawing

function Get-VisibleWindows {
    $windows = New-Object System.Collections.Generic.List[object]
    $callback = [WindowCaptureNative+EnumWindowsProc]{
        param([IntPtr]$Handle, [IntPtr]$Param)
        if (-not [WindowCaptureNative]::IsWindowVisible($Handle)) {
            return $true
        }
        $length = [WindowCaptureNative]::GetWindowTextLength($Handle)
        if ($length -le 0) {
            return $true
        }
        $builder = New-Object System.Text.StringBuilder($length + 1)
        [void][WindowCaptureNative]::GetWindowText($Handle, $builder, $builder.Capacity)
        $windowTitle = $builder.ToString()
        if ([string]::IsNullOrWhiteSpace($windowTitle)) {
            return $true
        }
        [uint32]$windowPid = 0
        [void][WindowCaptureNative]::GetWindowThreadProcessId($Handle, [ref]$windowPid)
        $windows.Add([pscustomobject]@{
            Hwnd = ("0x{0:X}" -f $Handle.ToInt64())
            HwndInt = $Handle.ToInt64()
            Pid = [int]$windowPid
            Title = $windowTitle
        })
        return $true
    }
    [void][WindowCaptureNative]::EnumWindows($callback, [IntPtr]::Zero)
    return $windows
}

function Resolve-TargetWindow {
    $windows = Get-VisibleWindows
    if ($Hwnd) {
        $clean = $Hwnd.Trim()
        if ($clean.StartsWith("0x")) {
            $targetInt = [Convert]::ToInt64($clean.Substring(2), 16)
        } else {
            $targetInt = [Convert]::ToInt64($clean, 10)
        }
        $matches = @($windows | Where-Object { $_.HwndInt -eq $targetInt })
    } else {
        $matches = @($windows)
        if ($ProcessId -gt 0) {
            $matches = @($matches | Where-Object { $_.Pid -eq $ProcessId })
        }
        if ($Title) {
            $matches = @($matches | Where-Object { $_.Title -like "*$Title*" })
        }
    }

    if ($matches.Count -ne 1) {
        Write-Error "Target window is ambiguous or missing. Use -List, then pass one exact -Hwnd. Match count: $($matches.Count)"
    }
    return $matches[0]
}

if ($List) {
    Get-VisibleWindows | Sort-Object Pid, Title | Format-Table -AutoSize Hwnd, Pid, Title
    exit 0
}

if (-not $ConfirmedTarget) {
    Write-Error "Refusing to capture without -ConfirmedTarget."
}

if (-not $Out) {
    Write-Error "Missing -Out."
}

$target = Resolve-TargetWindow
$handle = [IntPtr]$target.HwndInt

$rect = New-Object WindowCaptureNative+RECT
if (-not [WindowCaptureNative]::GetWindowRect($handle, [ref]$rect)) {
    Write-Error "GetWindowRect failed for $($target.Hwnd)."
}

$width = $rect.Right - $rect.Left
$height = $rect.Bottom - $rect.Top
if ($width -le 0 -or $height -le 0) {
    Write-Error "Window has invalid dimensions: ${width}x${height}."
}

$bitmap = New-Object System.Drawing.Bitmap($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$hdc = $graphics.GetHdc()
try {
    $ok = [WindowCaptureNative]::PrintWindow($handle, $hdc, 2)
} finally {
    $graphics.ReleaseHdc($hdc)
    $graphics.Dispose()
}

if (-not $ok) {
    $bitmap.Dispose()
    Write-Error "PrintWindow failed. Refusing to fall back to desktop or full-screen capture."
}

$outPath = [System.IO.Path]::GetFullPath($Out)
$outDir = [System.IO.Path]::GetDirectoryName($outPath)
if ($outDir -and -not [System.IO.Directory]::Exists($outDir)) {
    [System.IO.Directory]::CreateDirectory($outDir) | Out-Null
}

$bitmap.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
$bitmap.Dispose()

$file = Get-Item -LiteralPath $outPath
if ($file.Length -lt 1024) {
    Write-Error "Screenshot file is suspiciously small: $outPath"
}

Write-Output "Captured window $($target.Hwnd) PID $($target.Pid) to $outPath"
