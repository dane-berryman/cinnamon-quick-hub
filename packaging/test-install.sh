#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu

format=$1
old_package=$2
new_package=$3
expected_payload=$4
uuid=cinnamon-quick-hub@dane-berryman
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

case "$format" in
    deb)
        root="$work/root"
        mkdir -p "$root/var/lib/dpkg"
        touch "$root/var/lib/dpkg/status"
        package_manager() {
            dpkg --root="$root" --log="$work/dpkg.log" --force-not-root --force-script-chrootless --force-depends "$@"
        }
        install_package() { package_manager --install "$1"; }
        upgrade_package() { install_package "$1"; }
        remove_package() { package_manager --purge cinnamon-quick-hub; }
        installed_version() { dpkg-query --root="$root" -W -f='${Version}' cinnamon-quick-hub; }
        artifact_version() { dpkg-deb -f "$1" Version; }
        ;;
    rpm|arch)
        if [ "${QUICK_HUB_DISPOSABLE_CONTAINER:-}" != 1 ]; then
            echo "Run RPM and Arch lifecycle tests inside a disposable container." >&2
            exit 1
        fi
        root=""
        if [ "$format" = rpm ]; then
            install_package() { rpm -i --nodeps "$1"; }
            upgrade_package() { rpm -U --nodeps "$1"; }
            remove_package() { rpm -e --nodeps cinnamon-quick-hub; }
            installed_version() { rpm -q --qf '%{VERSION}-%{RELEASE}' cinnamon-quick-hub; }
            artifact_version() { rpm -qp --qf '%{VERSION}-%{RELEASE}' "$1"; }
        else
            install_package() { pacman -Udd --noconfirm "$1"; }
            upgrade_package() { install_package "$1"; }
            remove_package() { pacman -Rdd --noconfirm cinnamon-quick-hub; }
            installed_version() { pacman -Q cinnamon-quick-hub | cut -d ' ' -f 2; }
            artifact_version() { pacman -Qp "$1" | cut -d ' ' -f 2; }
        fi
        ;;
    *)
        echo "Unknown package format: $format" >&2
        exit 1
        ;;
esac

target="$root/usr/share/cinnamon/applets/$uuid"
checker="$root/usr/bin/cinnamon-quick-hub-check"
settings="$work/home/.config/cinnamon/spices/$uuid/1.json"
legacy_settings="$work/home/.cinnamon/configs/$uuid/1.json"
export HOME="$work/home"
mkdir -p "$(dirname "$settings")" "$(dirname "$legacy_settings")" "$target"
printf '%s\n' '{"test":true}' > "$work/expected-settings"
cp "$work/expected-settings" "$settings"
cp "$work/expected-settings" "$legacy_settings"

assert_settings() {
    cmp "$work/expected-settings" "$settings"
    cmp "$work/expected-settings" "$legacy_settings"
}

printf '%s\n' 'Existing unmanaged applet' > "$work/conflict"
cp "$work/conflict" "$target/applet.js"
if install_package "$old_package"; then
    echo "Installed over an unmanaged system applet" >&2
    exit 1
fi
cmp "$work/conflict" "$target/applet.js"
rm "$target/applet.js"
rmdir "$target"

mkdir -p "$(dirname "$checker")"
cp "$work/conflict" "$checker"
if install_package "$old_package"; then
    echo "Installed over an unmanaged checker command" >&2
    exit 1
fi
cmp "$work/conflict" "$checker"
rm "$checker"

old_version=$(artifact_version "$old_package")
new_version=$(artifact_version "$new_package")
[ "$old_version" != "$new_version" ]
if [ "$new_version" = 0.0.0-1 ]; then
    fixture_package=$old_package
    old_package=$new_package
    new_package=$fixture_package
    old_version=$(artifact_version "$old_package")
    new_version=$(artifact_version "$new_package")
fi
install_package "$old_package"
[ "$(installed_version)" = "$old_version" ]
diff -r -x '.cinnamon-quick-hub-*' "$expected_payload" "$target"
assert_settings
export XDG_DATA_HOME="$work/home/.local/share"
export XDG_DATA_DIRS="$root/usr/share"
"$checker"
user_applet="$XDG_DATA_HOME/cinnamon/applets/$uuid"
mkdir -p "$user_applet"
cp "$work/conflict" "$user_applet/applet.js"
if "$checker"; then
    echo "The checker missed a per-user copy shadowing the system installation" >&2
    exit 1
fi

upgrade_package "$new_package"
[ "$(installed_version)" = "$new_version" ]
diff -r -x '.cinnamon-quick-hub-*' "$expected_payload" "$target"
assert_settings

remove_package
[ ! -e "$target/applet.js" ]
[ ! -e "$checker" ]
cmp "$work/conflict" "$user_applet/applet.js"
assert_settings
echo "Passed unmanaged-conflict, install, upgrade, removal, and settings checks for $format."
