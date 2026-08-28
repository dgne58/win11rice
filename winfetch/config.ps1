# ===== WINFETCH CONFIGURATION =====

# $image = "~/winfetch.png"
# $noimage = $true

# Display image using ASCII characters
# $ascii = $true

# Set the version of Windows to derive the logo from.
# $logo = "Windows 10"

# Specify width for image/logo
# $imgwidth = 24

# Specify minimum alpha value for image pixels to be visible
# $alphathreshold = 50

# Custom ASCII Art
# This should be an array of strings, with positive
# height and width equal to $imgwidth defined above.
# $CustomAscii = @(
#     "⠀⠀⠀⠀⠀⠀ ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣾⣿⣦⠀ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣶⣶⣾⣷⣶⣆⠸⣿⣿⡟⠀ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⠀⣠⣾⣷⡈⠻⠿⠟⠻⠿⢿⣷⣤⣤⣄⠀⠀ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⣴⣿⣿⠟⠁⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣦⠀ ⠀"
#     "⠀⠀⠀⢀⣤⣤⡘⢿⣿⡏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢹⣿⣿⡇ ⠀"
#     "⠀⠀⠀⣿⣿⣿⡇⢸⣿⡁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢈⣉⣉⡁ ⠀"
#     "⠀⠀⠀⠈⠛⠛⢡⣾⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⣿⣿⡇ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⠻⣿⣿⣦⡀⠀⠀⠀⠀⠀⠀⢀⣴⣿⣿⠟⠀ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⡿⢁⣴⣶⣦⣴⣶⣾⡿⠛⠛⠋⠀⠀ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⠿⠿⢿⡿⠿⠏⢰⣿⣿⣧⠀⠀ ⠀"
#     "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⢿⣿⠟⠀⠀ ⠀"
# )

# Make the logo blink
# $blink = $true

# Display all built-in info segments.
# $all = $true

# Add a custom info line
# function info_custom_time {
#     return @{
#         title = "Time"
#         content = (Get-Date)
#     }
# }

# Configure which disks are shown
# $ShowDisks = @("C:", "D:")
# Show all available disks
# $ShowDisks = @("*")

# Configure which package managers are shown
# disabling unused ones will improve speed
# $ShowPkgs = @("winget", "scoop", "choco")

# Use the following option to specify custom package managers.
# Create a function with that name as suffix, and which returns
# the number of packages. Two examples are shown here:
# $CustomPkgs = @("cargo", "just-install")
# function info_pkg_cargo {
#     return (cargo install --list | Where-Object {$_ -like "*:" }).Length
# }
# function info_pkg_just-install {
#     return (just-install list).Length
# }

# Configure how to show info for levels
# Default is for text only.
# 'bar' is for bar only.
# 'textbar' is for text + bar.
# 'bartext' is for bar + text.
# $cpustyle = 'bar'
# $memorystyle = 'textbar'
# $diskstyle = 'bartext'
# $batterystyle = 'bartext'


# Remove the '#' from any of the lines in
# the following to **enable** their output.

$DefaultSegments = @(
    "title"
    "dashes"
    "os"
    "computer"
    "kernel"
    "motherboard"
    # "custom_time"  # use custom info line
    "uptime"
    # "ps_pkgs"  # takes some time
    "pkgs"
    "pwsh"
    "resolution"
    "terminal"
    # "theme"
    "cpu"
    "gpu"
    # "cpu_usage"
    "memory"
    "disk"
    # "battery"
    # "locale"
    # "weather"
    # "local_ip"
    # "public_ip"
    "blank"
    "colorbar"
)
# ============================================================
# ACHERON
# Eldfetch x Bejkon inspired Winfetch configuration
# ============================================================

$ESC = [char]27

# ------------------------------------------------------------
# COLORS
# ------------------------------------------------------------

$reset = "${ESC}[0m"

$acid       = "${ESC}[38;2;229;231;235m"
$acidBright = "${ESC}[38;2;248;248;248m"
$acidDim    = "${ESC}[38;2;75;86;92m"

$fg         = "${ESC}[38;2;215;218;222m"
$fgDim      = "${ESC}[38;2;115;120;124m"

$cyan       = "${ESC}[38;2;195;199;203m"
$blue       = "${ESC}[38;2;165;170;175m"
$purple     = "${ESC}[38;2;135;140;145m"
$pink       = "${ESC}[38;2;105;110;115m"
$yellow     = "${ESC}[38;2;80;85;90m"


# ------------------------------------------------------------
# MONSTER ASCII
#
# Your original image cropped to its actual 46-column width.
# ------------------------------------------------------------

$imgwidth = 38

$Monster = @(
""
""
"                          .##..."
"     .                 .--.  .-+###."
"     ..              .           ####."
"    # .                          -####"
"    .                             ####"
"   #.                       .-.  .###."
"   #.                      ###########"
"  .##.                   .############"
"   ###+                 .###########+#"
"   ####+               #############+#"
"   +####+             #############++#"
"   +#####+           .###########+++#-"
"    #####+.         .###########+++++"
"    .#####-.       .############++--"
"     +###.-.       .########+++---."
"      .+++. .        .#+###+--."
"          .         +-  . .."
)


# Render the artwork in one consistent monochrome white.

$CustomAscii = for ($i = 0; $i -lt $Monster.Count; $i++) {

    "$acidBright$($Monster[$i])$reset"
}


# ------------------------------------------------------------
# WINFETCH SETTINGS
# ------------------------------------------------------------

$ShowDisks = @($env:SystemDrive)

$ShowPkgs = @(
    "scoop",
    "choco"
)

$cpustyle    = "text"
$memorystyle = "text"
$diskstyle   = "text"


# ------------------------------------------------------------
# FORMATTING
# ------------------------------------------------------------

$PanelWidth = 44


function Line {
    param([string]$Text)

    @{
        title   = ""
        content = $Text
    }
}


function Fit-Text {
    param(
        [string]$Text,
        [int]$Width
    )

    if ($null -eq $Text) {
        return ""
    }

    $Text = [string]$Text

    if ($Text.Length -gt $Width) {
        return $Text.Substring(0, $Width - 1) + "…"
    }

    return $Text.PadRight($Width)
}


function Data-Row {
    param(
        [string]$Icon,
        [string]$Label,
        [string]$Value
    )

    $Label = $Label.ToUpper().PadRight(8)
    # The fixed fields before the value occupy 14 columns, leaving 29
    # value columns inside the 44-column panel.
    $Value = Fit-Text $Value 29

    return (
        $fgDim +
        "│  " +

        $acid +
        $Icon +

        $fgDim +
        "  " +

        $fg +
        $Label +

        $fgDim +
        " " +

        $fg +
        $Value +

        $fgDim +
        " │" +

        $reset
    )
}


function Blank-Row {
    return (
        $fgDim +
        "│" +
        (" " * $PanelWidth) +
        "│" +
        $reset
    )
}


function Split-Row {
    return (
        $fgDim +
        "├─────────────── " +
        $acid +
        "◈" +
        $fgDim +
        " ──────────────────────────┤" +
        $reset
    )
}


# ------------------------------------------------------------
# FETCH PANEL
# ------------------------------------------------------------

function info_acheron {

    $osText  = (info_os).content
    # BIOS registry data is much cheaper than another Win32_ComputerSystem query.
    $bios = Get-ItemProperty -Path 'HKLM:\HARDWARE\DESCRIPTION\System\BIOS' -ErrorAction SilentlyContinue
    $hostpc = if ($bios.SystemManufacturer -or $bios.SystemProductName) {
        "$($bios.SystemManufacturer) $($bios.SystemProductName)".Trim()
    }
    else {
        $env:COMPUTERNAME
    }
    $user    = "$env:USERNAME@$env:COMPUTERNAME"
    $uptime  = (info_uptime).content

    $cpu     = (info_cpu).content
    $memory  = (info_memory).content

    $shell = "PowerShell v$($PSVersionTable.PSVersion)"
    $term  = if ($env:WT_SESSION) { "Windows Terminal" } else { (info_terminal).content }

    # Avoid the multi-second cold start of Win32_VideoController.
    $displayAdapters = @(
        Get-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\*' -ErrorAction SilentlyContinue |
        Where-Object { $_.DriverDesc } |
        Select-Object -ExpandProperty DriverDesc -Unique
    )
    $gpu = if ($displayAdapters.Count) { $displayAdapters -join " / " } else { "unknown" }

    Add-Type -AssemblyName System.Windows.Forms
    $screens = @([System.Windows.Forms.Screen]::AllScreens)
    $display = if ($screens.Count) {
        ($screens | ForEach-Object { "$($_.Bounds.Width)x$($_.Bounds.Height)" }) -join " / "
    }
    else {
        "unknown"
    }

    try {
        $pingReply = [System.Net.NetworkInformation.Ping]::new().Send("google.com", 350)
        $ping = if ($pingReply.Status -eq 'Success') { "$($pingReply.RoundtripTime) ms · google.com" } else { "offline" }
    }
    catch {
        $ping = "offline"
    }


    # Use the system drive only.
    $diskItems = @(info_disk)

    if ($diskItems.Count -gt 0) {
        $disk = $diskItems[0].content
    }
    else {
        $disk = "unknown"
    }


    return @(

        # Small Bejkon-ish nameplate
        Line (
            "                " +
            $fgDim +
            "a c h e r o n" +
            $reset
        )


        # Eldfetch ornament
        Line (
            "       " +
            $fgDim +
            "‹·──────────·› " +
            $acid +
            "◇" +
            $fgDim +
            " ‹·──────────·›" +
            $reset
        )


        # Bejkon box
        Line (
            $fgDim +
            "┌────────────────────────────────────────────┐" +
            $reset
        )


        Line (
            Data-Row "" "OS" $osText
        )

        Line (
            Data-Row "" "User" $user
        )

        Line (
            Data-Row "󱎫" "Uptime" $uptime
        )


        Line (
            Split-Row
        )


        Line (
            Data-Row "" "Host" $hostpc
        )

        Line (
            Data-Row "" "CPU" $cpu
        )

        Line (
            Data-Row "󰢮" "GPU" $gpu
        )

        Line (
            Data-Row "󰍛" "Memory" $memory
        )

        Line (
            Data-Row "" "Disk" $disk
        )

        Line (
            Data-Row "󰍹" "Display" $display
        )

        Line (
            Split-Row
        )


        Line (
            Data-Row "" "Shell" $shell
        )

        Line (
            Data-Row "" "Term" $term
        )

        Line (
            Data-Row "󰖟" "Ping" $ping
        )


        # Bejkon-style multicolor footer
        Line (
            $fgDim +
            "└──────── " +

            $acid +
            " " +

            $cyan +
            " " +

            $blue +
            " " +

            $purple +
            " " +

            $pink +
            " " +

            $yellow +
            " " +

            $fg +
            "" +

            $fgDim +
            " ─────────────────────┘" +

            $reset
        )


        # Eldfetch ornament again
        Line (
            "       " +
            $fgDim +
            "‹·──────────·› " +
            $acid +
            "◇" +
            $fgDim +
            " ‹·──────────·›" +
            $reset
        )

    )
}


# ------------------------------------------------------------
# OUTPUT
# ------------------------------------------------------------

@(
    "acheron"
)
