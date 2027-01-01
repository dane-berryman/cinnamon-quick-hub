# Cinnamon Quick Hub

Cinnamon Quick Hub puts Wi-Fi, Bluetooth, VPN, sound, brightness and power controls in one menu on your Cinnamon panel. Expand a pill to see more options, such as available networks or connected phones.

<img src="screenshots/quick-settings.png" width="416" alt="Cinnamon Quick Hub on Cinnamon with volume and brightness sliders, Wi-Fi, Bluetooth and KDE Connect pills">

This fork of [Lucio Torelli’s Quick Settings for Linux Mint](https://github.com/luciotorelli/quicksettings-mint) adds KDE Connect integration, a panel clock, and tray overflow. It requires Cinnamon 6.8 or newer. It has been tested on Linux Mint 27 with Cinnamon 6.8.7 on X11 and on Fedora 45 with Cinnamon 6.8.4.

## What’s new in this fork

### Panel clock and calendar

In **Configure → Clock**, enable **Show the clock beside Cinnamon Quick Hub**. If you already have a Calendar applet, remove it from the panel to avoid a duplicate clock and shortcut. Click the time or press **Super+C** to open the calendar. Click the date heading to return to today.

Choose 12-hour or 24-hour time. Turn on **Blink the colon** to blink the separator between hours and minutes. With seconds visible, turn off **Blink only the colon between hours and minutes** to blink both separators. The Clock page also controls the date, week numbers, calendar events and keyboard shortcut. The month and event views use Cinnamon’s installed Calendar modules.

### Tray Overflow

Right-click Cinnamon Quick Hub, choose **Configure → Tray Overflow** and turn on **Show the system tray in Cinnamon Quick Hub**. This feature is off by default. Once your icons appear, remove the standalone Tray Overflow or XApp Status applet from the panel to avoid duplicates. On X11, remove the legacy **System Tray** applet from the panel to let Quick Hub manage XEmbed icons such as Proton Pass. If System Tray is enabled, it keeps those icons. To put Proton Pass in the overflow, turn off its switch under **Icons shown in the panel**. XEmbed icons support pinning and hiding but do not report XApp attention changes.

Click the arrow beside the Wi-Fi, Bluetooth and battery button to open the overflow. In **Configure → Tray Overflow**, use the switches under **Icons shown in the panel** to pin or hide individual apps directly on the page. Hidden apps can temporarily return to the panel when their icons change. The Tray Overflow settings also control new icons, hover delays, the hidden count and the popup grid.

The integrated tray uses XApp and has its own preferences. It includes an adaptation of [electricar’s Tray Overflow v2.0](https://github.com/electricar/tray-overflow/releases/tag/v2.0), copyright 2026 electricar, based on Cinnamon’s XApp Status Applet.

### KDE Connect

Open Cinnamon Quick Hub to see the name of your connected device or the number of connected devices. Click the **KDE Connect** pill to expand it.

By default the pill shows **Ring**, **Browse files** and **Send file**. Enable other actions under **Configure → KDE Connect**. The header shows mobile signal bars, network type and battery percentage for the selected device. Each page holds six actions. **Next device** switches between connected devices. Quick Hub hides actions for plugins that the selected device has not loaded.

- Ring or ping a device, send a custom ping, browse files, share files, text, links or the clipboard, and open Messages.
- Check battery, mobile signal and notifications, control media playback, and view encryption information.
- Manage pairing, refresh devices, and use remote commands where supported.

The pill uses KDE Connect's desktop app, command-line tools and D-Bus service. The action dialogs use Python 3 with PyGObject and GTK 3. The optional **Manage Devices** button opens KDE Connect for pairing and plugin settings.

### Screenshot detection

The screenshot button opens an interactive capture window. It prefers `cinnamon-screenshot` and falls back to `gnome-screenshot` on systems that use the older tool. If neither is installed, the button stays hidden.

### Optional external monitor controls

The applet skips external monitor detection when `ddcutil` is missing. Volume and laptop brightness controls work independently. External brightness and contrast controls require a DDC/CI-compatible monitor and permission to access its I²C bus.

## Install

Download the package for your distribution from [GitHub Releases](https://github.com/dane-berryman/cinnamon-quick-hub/releases). Cinnamon 6.8 or newer must be available on your distribution. The packages contain the same architecture-independent applet files.

| System | Install a downloaded package |
| --- | --- |
| Linux Mint, Debian, Ubuntu | `sudo apt install ./cinnamon-quick-hub_1.2.3-1_all.deb` |
| Fedora | `sudo dnf install ./cinnamon-quick-hub-1.2.3-1.noarch.rpm` |
| openSUSE | `sudo zypper install ./cinnamon-quick-hub-1.2.3-1.noarch.rpm` |
| Arch Linux | `sudo pacman -U ./cinnamon-quick-hub-1.2.3-1-any.pkg.tar.zst` |

Replace `1.2.3` with the downloaded version. If you downloaded `SHA256SUMS` next to the package, check it with `sha256sum --check --ignore-missing SHA256SUMS`.

For a per-user installation, unpack the standalone ZIP into `${XDG_DATA_HOME:-$HOME/.local/share}/cinnamon/applets/`. The ZIP contains the applet UUID directory. You can also install a development copy from Git as your regular user.

```bash
git clone https://github.com/dane-berryman/cinnamon-quick-hub.git
cd cinnamon-quick-hub
mkdir -p ~/.local/share/cinnamon/applets
cp -R cinnamon-quick-hub@dane-berryman ~/.local/share/cinnamon/applets/
```

Right-click the Cinnamon panel, select **Applets**, find **Cinnamon Quick Hub** and click **+**. Right-click the applet and choose **Configure** to change which pills and sliders appear.

Cinnamon Quick Hub has its own applet ID. If upgrading from Quick Settings (`quicksettings@luciotorelli`), remove the old panel entry to avoid duplicates. The two applets store preferences separately.

## Update

If Keep Awake is on in an older copy of Quick Hub, turn it off before updating so that copy can restore your timeout settings. The current version uses a Cinnamon session inhibitor and releases it when you turn the pill off or remove the applet.

For a native package, install the new version with the same package manager. To remove it, use `sudo apt remove cinnamon-quick-hub`, `sudo dnf remove cinnamon-quick-hub`, `sudo zypper remove cinnamon-quick-hub`, or `sudo pacman -R cinnamon-quick-hub`. Native packages install the applet under `/usr/share/cinnamon/applets/`. They leave your Cinnamon applet settings in your home directory during install, upgrade, and removal.

Keep one applet copy per machine or user. A ZIP, manual, or Spices copy under your user data directory takes precedence over a native package. Run `cinnamon-quick-hub-check` as your regular user after installing a native package to list the copies Cinnamon can find. If it reports a conflict, move the unwanted UUID directory outside the applet search paths. The applet also warns when it sees multiple copies. Native packages reject an existing unmanaged system applet that would be overwritten.

To update a Git checkout installed by hand, run:

```bash
git pull --ff-only
cp -R cinnamon-quick-hub@dane-berryman ~/.local/share/cinnamon/applets/
```

If the applet is already running, log out and back in to load the updated files.

## Build packages

From the main repository, use Python 3.11 or newer and select an output directory outside the applet source directory.

```bash
python3 packaging/build.py archives 1.2.3 dist
python3 packaging/build.py deb 1.2.3 dist
python3 packaging/build.py rpm 1.2.3 dist
python3 packaging/build.py arch 1.2.3 dist
```

Run the commands for the formats you need. DEB uses `dpkg-deb`, RPM uses `rpmbuild`, and Arch uses the included [PKGBUILD](packaging/arch/PKGBUILD) with `makepkg` and `base-devel` as a regular user. Every format stages the applet through `spices/build.py`. The minimum Cinnamon version for native packages comes from `metadata.json`.

The archive build produces a standalone ZIP and a Spices submission tarball. For an unpacked submission tree, run `python3 spices/build.py /path/to/output`, then run the [official validator](https://github.com/linuxmint/cinnamon-spices-applets/blob/master/validate-spice) from that output directory with `cinnamon-quick-hub@dane-berryman` as its argument. Submit updates to the Spices fork separately using the generated directory and upstream review process.

The Linux packages workflow builds and tests packages on pull requests and assembles the five versioned artifacts with `SHA256SUMS`. A stable tag such as `v1.2.3` publishes that bundle to this repository's GitHub Releases after verifying its checksums and confirming the tag still points to the built commit.

The package lifecycle checks exercise file conflicts, installation, upgrade, removal, and settings preservation. The native tests bypass dependency installation in disposable environments. A passing package test does not establish Cinnamon desktop compatibility on every distro or verify optional hardware and services. The applet's desktop testing is listed above.

## License

Cinnamon Quick Hub is licensed under [GPL-2.0-or-later](cinnamon-quick-hub@dane-berryman/LICENSE). See [NOTICE](cinnamon-quick-hub@dane-berryman/NOTICE) for upstream credits and changes.
