# Quick Settings for Cinnamon

Quick Settings puts Wi-Fi, Bluetooth, VPN, sound, brightness and power controls in one menu on your Cinnamon panel. Expand a pill to see more options, such as available networks or connected phones.

<img src="screenshots/quick-settings.png" width="416" alt="Quick Settings on Cinnamon with volume and brightness sliders, Wi-Fi, Bluetooth and KDE Connect pills">

This fork of [Lucio Torelli’s Quick Settings for Linux Mint](https://github.com/luciotorelli/quicksettings-mint) adds KDE Connect integration and support for Cinnamon 6.8. The applet has been tested on Fedora 45 with Cinnamon 6.8.4.

## What’s new in this fork

### KDE Connect

Open Quick Settings to see the name of your connected device or the number of connected devices. Click the **KDE Connect** pill to expand it.

- Choose **Ring** beside a phone to find it without leaving Quick Settings.
- Choose **Manage Devices** to open KDE Connect and pair a device.

Only paired, reachable devices appear in the list. If the list is empty, check that your phone is paired and reachable. The pill appears when `kdeconnect-app` is installed. You can hide it in the applet settings.

### Screenshot detection

The screenshot button opens an interactive capture window. It prefers `cinnamon-screenshot` and falls back to `gnome-screenshot` on systems that use the older tool. If neither is installed, the button stays hidden.

### Optional external monitor controls

The applet skips external monitor detection when `ddcutil` is missing. Volume and laptop brightness controls work independently. External brightness and contrast controls require a DDC/CI-compatible monitor and permission to access its I²C bus.

## Install

With Git installed, run these commands as your regular user.

```bash
git clone https://github.com/dane-berryman/quicksettings-cinnamon.git
cd quicksettings-cinnamon
mkdir -p ~/.local/share/cinnamon/applets
cp -R quicksettings@luciotorelli ~/.local/share/cinnamon/applets/
```

Right-click the Cinnamon panel, select **Applets**, find **Quick Settings** and click **+**. Right-click the applet and choose **Configure** to change which pills and sliders appear.

This fork keeps the original applet ID, `quicksettings@luciotorelli`. Installing it over a local copy of the original replaces that copy’s files. Back up any local edits first.

## Update

From inside your cloned repository, run the following commands.

```bash
git pull --ff-only
cp -R quicksettings@luciotorelli ~/.local/share/cinnamon/applets/
```

If the applet is already running, log out and back in to load the updated files.
