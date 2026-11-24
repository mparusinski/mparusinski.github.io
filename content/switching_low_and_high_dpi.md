Title: Switching between High DPI and Low DPI in XMonad
Date: 2025-03-05 12:00
Modified: 2026-10-14 13:16
Category: xmonad
Tags: xmonad, highdpi, lowdpi, linux, technology
Slug: switching-between-high-low-dpi
Authors: Michal Parusinski
Summary: I have created scripts to help automatically switch between low DPI and high DPI settings in XMonad which comes in handy on a high DPI laptop that may be connected to low DPI monitors
Status: published

# Context

I enjoy using a tiling window manager on Linux. However it is hard to get it to work with my multiple monitor requirements.

My situation can be described as follows: 1. I have multiple monitors, not all of them have the same DPI. 2. Not all of them are connected at the same time as I use a laptop. Sometimes I have no monitors, sometimes three. And I like to plug them while the session is open. 3. Whenever possible I would like to have the highest DPI setting possible.

DPI means dots per inch and loosely speaking refers to resolution. High DPI monitors have such a high resolution they require bigger fonts and upscaling.

In general on Linux, Wayland based window managers and desktop environments, like GNOME or Hyprland handle high DPI settings the best. They support fractional scaling (for when monitors are halfway between low and high DPI). They work nicely with mixed setups as described above.

However I am not yet satisfied with either GNOME (which isn’t a dynamic tiling window manager), or Hyprland (which seems to have a static approach to multiple monitors). And I haven’t tried Sway yet. In the future I plan to revisit Sway and Hyprland but in the meantime I wanted to get XMonad to work well because I like how XMonad handles multiple monitors.

# Finding out current DPI

I wrote a simple script using `xdpyinfo` to fetch information about the current DPI:

```
#!/usr/bin/env bash
xdpyinfo | grep dots | tr -s ' ' | cut -d ' ' -f 3 | cut -d 'x' -f 1
```

This will return a number giving the current DPI setting. The purpose of this script is to allow XMonad to tell the DPI setting and adapt accordingly. In my case I use it to tell which XMobar config to load (either a low DPI setting or a high DPI setting).

# Creating configs for each DPI setting

The main trick I use for multiple DPI settings is having multiple config files for each DPI config. The files I differentiate are: \* `.xsession` files for loading Xft settings \* `xmobarrc` files for the XMobar status bar (with different DPI settings)

So for instance here are the two x session files

| File | Low DPI | High DPI |
| --- | --- | --- |
| X Session file | `Xft.dpi: 96 Xft.autohint: 0 Xft.lcdfilter: lcddefault Xft.hintstyle: hintfull Xft.hinting: 1 Xft.antialias: 1 Xft.rgba: rgb` | `Xft.dpi: 192 Xft.autohint: 0 Xft.lcdfilter: lcddefault Xft.hintstyle: hintfull Xft.hinting: 1 Xft.antialias: 1 Xft.rgba: rgb` |
| XMobar config | `Config { overrideRedirect = False , font = "Fira Code 12" , additionalFonts = [ "Font Awesome 6 Free Solid 12" , "Font Awesome 6 Brands 12" ] , bgColor = "#2E383C" , fgColor = "#D3C6AA" , dpi = 96 , position = TopH 30 , commands = [ Run Cpu [ "-L", "5" , "-H", "50" , "--high", "red" , "--low", "green" ] 10 , Run Battery [ "--template", ": % - " , "--" , "-O", "AC" , "-o", "Bat" , "--high", "green" , "--low", "red" ] 10 , Run Memory ["--template", "Mem: %"] 10 , Run Date "%a %Y-%m-%d %H:%M" "date" 10 , Run XMonadLog ] , sepChar = "%" , alignSep = "}{" , template = "%XMonadLog% }{ %battery% \| %cpu% \| %memory% \| %date% " }` | `Config { overrideRedirect = False , font = "Fira Code 12" , additionalFonts = [ "Font Awesome 6 Free Solid 12" , "Font Awesome 6 Brands 12" ] , bgColor = "#2E383C" , fgColor = "#D3C6AA" , dpi = 192 , position = TopH 60 , commands = [ Run Cpu [ "-L", "5" , "-H", "50" , "--high", "red" , "--low", "green" ] 10 , Run Battery [ "--template", ": % - " , "--" , "-O", "AC" , "-o", "Bat" , "--high", "green" , "--low", "red" ] 10 , Run Memory ["--template", "Mem: %"] 10 , Run Date "%a %Y-%m-%d %H:%M" "date" 10 , Run XMonadLog ] , sepChar = "%" , alignSep = "}{" , template = "%XMonadLog% }{ %battery% \| %cpu% \| %memory% \| %date% " }` |

The main notable thing is that the font DPI changes in both cases. The rest is not important in this context.

# Toggling between DPI settings

To switch between the two DPI settings, a second script is created :

```
#!/usr/bin/env bash

DPI=$(~/.local/bin/what-dpi.sh)
if [ "$DPI" -eq "192" ]; then
    echo "Switching to low DPI (96)"
    xrdb -merge ~/.config/xsession/xsession.lowdpi
    xrandr -s 1920x1080
else
    echo "Switching to high DPI (192)"
    xrdb -merge ~/.config/xsession/xsession.hidpi
    xrandr -s 3840x2160
fi
```

This script picks up the current DPI setting and applies the new setting matching the opposite DPI setting. It does two things : 1. Change the Xft settings for fonts 2. Change the screen resolution

# Incorporating in XMonad

Now we incorporate the logic into XMonad. First I define a data type (to follow good programming practices)

```
data DPI = HiDPI | LowDPI
```

I create a status bar hook that takes a DPI as an input (and monitor number) and creates the appropriate instances of XMobar:

```
import XMonad.Hooks.StatusBar
import XMonad.Hooks.StatusBar.PP

mySB num dpi = statusBarProp ( "xmobar -x " ++ show num ++ dpiConf dpi) (pure myXmobarPP)
  where dpiConf LowDPI = " ~/.config/xmobar/xmobarrc.lowdpi"
        dpiConf HiDPI  = " ~/.config/xmobar/xmobarrc.hidpi"

myXmobarPP :: PP
myXmobarPP = def
  { ppSep             = " | "
  , ppCurrent         = xmobarColor "#7FBBB3" "" . wrap "[" "]"
  , ppVisible         = xmobarColor "#A7C080" "" . wrap "[" "]"
  , ppHidden          = xmobarColor "#E67E80" "" . wrap "(" ")"
  , ppHiddenNoWindows = xmobarColor "#D3C6AA" "" . wrap " " " "
  , ppTitle           = xmobarColor "#D3C6AA" "" . shorten 60
  , ppTitleSanitize   = xmobarStrip
  }
```

I then hook this into the main script

```
fetchDPI :: IO DPI
fetchDPI = do
  (_, maybeOutH, _, _) <- createProcess shellCmd { std_out = CreatePipe }
  maybe (return LowDPI) processOut maybeOutH
  where shellCmd = shell "~/.local/bin/what-dpi.sh"
        processOut :: Handle -> IO DPI
        processOut h = do
          output <- hGetLine h
          let currDpi = readMaybe output :: Maybe Int
          return $ maybe HiDPI intToDPIEnum currDpi
          where intToDPIEnum x = if x == 192 then HiDPI else LowDPI

main :: IO ()
main = do
  dpi <- fetchDPI
  xmonadMain dpi
  where xmonadMain dpi = xmonad
                       . ewmhFullscreen
                       . ewmh
                       . withEasySB (mySB 0 dpi) toggleStrutsKey
                       . withEasySB (mySB 1 dpi) toggleStrutsKey
                       $ myConfig dpi
                       where toggleStrutsKey :: XConfig Layout -> (KeyMask, KeySym)
                             toggleStrutsKey XConfig { modMask = myModMask } = (myModMask, xK_b)
```

So let’s explain what happens : 1. When XMonad launches it fetches the current DPI from the `what-dpi.sh` script. This part is done in `fetchDPI` and it is basically a lot of boilerplate code to start a process and return the DPI setting with lots of error off ramps to default to a low DPI setting (in exotic cases it is safer to assume low DPI) 2. Launch the status bar using withEasySB multiple times as we may have multiple monitors with the appropriate DPI setting.

Now this allows XMonad upon start to adapt but not when monitors are plugged in or plugged out. For this I create a keyboard shortcut as follows

```
myKeys     =
  [ ("M-v",                     toggleSmartSpacing)
  , ("<XF86MonBrightnessUp>",   spawn "brightnessctl s +10%")
  , ("<XF86MonBrightnessDown>", spawn "brightnessctl s 10-%")
  , ("<XF86AudioRaiseVolume>",  raiseVolume 3 >> return ())
  , ("<XF86AudioLowerVolume>",  lowerVolume 3 >> return ())
  , ("<XF86AudioMute>",         toggleMute >> return ())
  , ("C-<Print>",               spawn "scrot -s")
  , ("C-'",                     spawn "~/.local/bin/switch-dpi.sh; killall xmobar; xmonad --restart")
  ]
```

Here I add a keyboard shortcut Control-’ to request a DPI switch, kill XMobar and restart XMonad.
