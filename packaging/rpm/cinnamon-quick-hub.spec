Name:           cinnamon-quick-hub
Version:        %{quickhub_version}
Release:        1
Summary:        Quick settings for the Cinnamon desktop
License:        GPL-2.0-or-later
URL:            https://github.com/dane-berryman/cinnamon-quick-hub
Source0:        cinnamon-quick-hub-payload.tar.gz
Source1:        preinstall.sh
Source2:        cinnamon-quick-hub-check
BuildArch:      noarch
Requires:       cinnamon >= %{quickhub_cinnamon}

%description
Cinnamon panel applet for network, sound, display, and power controls.

%prep
%setup -q -n %{quickhub_uuid}

%install
destination="%{buildroot}%{_datadir}/cinnamon/applets/%{quickhub_uuid}"
install -d "$destination"
cp -a . "$destination/"
touch "$destination/.cinnamon-quick-hub-rpm"
install -Dm0755 %{SOURCE2} "%{buildroot}%{_bindir}/cinnamon-quick-hub-check"

%pre -f %{SOURCE1}

%files
%license LICENSE
%{_datadir}/cinnamon/applets/%{quickhub_uuid}
%{_bindir}/cinnamon-quick-hub-check
