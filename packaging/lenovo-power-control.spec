Name:           lenovo-power-control
Version:        2.0.1
Release:        1%{?dist}
Summary:        Monitor batteries and manage supported charging modes
License:        LicenseRef-Redistribution-Pending
URL:            https://github.com/mrshoaibxbd/lenovo-power-control-linux
Source0:        %{name}_%{version}.orig.tar.xz
BuildArch:      noarch
BuildRequires:  meson
BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
Requires:       upower
Requires:       /usr/bin/pkexec
Requires:       python3-cairo
%if 0%{?suse_version}
BuildRequires:  glib2-tools
Requires:       python3-gobject
Requires:       python3-gobject-cairo
Requires:       typelib-1_0-Gtk-4_0 >= 4.8
Requires:       typelib-1_0-Adw-1 >= 1.2
%else
BuildRequires:  glib2
Requires:       python3-gobject
Requires:       gtk4 >= 4.8
Requires:       libadwaita >= 1.2
%endif

%description
A GTK desktop battery dashboard for UPower with authenticated charging controls.
For maintainer review pending a redistribution license.

%prep
%autosetup -n %{name}-%{version}

%build
%meson -Dmodule_dir=%{python3_sitelib}
%meson_build

%install
%meson_install

%check
desktop-file-validate data/*.desktop
glib-compile-schemas --strict --dry-run data
grep -q '^#!/usr/bin/python3 -IS$' %{buildroot}/usr/libexec/%{name}/%{name}-helper

%files
%doc README.md CHANGELOG.md SECURITY.md
%{_bindir}/%{name}
%{python3_sitelib}/lenovo_power_control/
/usr/libexec/%{name}/
%{_datadir}/applications/*.desktop
%{_datadir}/icons/hicolor/scalable/apps/*.svg
%{_datadir}/metainfo/*.xml
%{_datadir}/polkit-1/actions/*.policy
%{_datadir}/glib-2.0/schemas/*.gschema.xml
