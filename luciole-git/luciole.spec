# Luciole, tracking the upstream main branch. Upstream has no release tags yet
# (VERSION is 0.1.0), so this follows the git archive like the other -git
# packages in this repo.
#
# The build uses the project's justfile instead of the %%meson macros:
# `just configure release /usr` + `just build release`, then
# `just install release` with DESTDIR.

%global snap_date %(date -u +%%Y%%m%%d)

Name:           luciole
Version:        0.1.0
Release:        1.%{snap_date}%{?dist}
Summary:        Native Wayland file manager using Noctalia rendering and controls (main branch)

License:        MIT
URL:            https://github.com/noctalia-dev/luciole
Source0:        https://github.com/noctalia-dev/luciole/archive/refs/heads/main.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  meson >= 1.1
BuildRequires:  ninja-build
BuildRequires:  just
BuildRequires:  pkgconf
BuildRequires:  desktop-file-utils
BuildRequires:  pkgconfig(wayland-protocols) >= 1.49
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-cursor)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(libcurl) >= 7.85
BuildRequires:  pkgconfig(libxml-2.0) >= 2.9
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(cairo-ft)
BuildRequires:  pkgconfig(pango) >= 1.50
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(pangoft2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(gdk-pixbuf-2.0) >= 2.42
BuildRequires:  pkgconfig(librsvg-2.0)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(libacl)
BuildRequires:  pkgconfig(tomlplusplus) >= 3.4
BuildRequires:  pkgconfig(nlohmann_json)
BuildRequires:  stb_image_resize2-devel

Requires:       gvfs
Recommends:     shared-mime-info
Recommends:     adwaita-icon-theme
Recommends:     gsettings-desktop-schemas
Recommends:     dconf
Recommends:     glycin-loaders
Recommends:     glib-networking
Recommends:     gvfs-smb
Recommends:     gvfs-fuse
Recommends:     ffmpeg-free
Recommends:     ffmpegthumbnailer
Recommends:     poppler-utils
Recommends:     7zip
Recommends:     xdg-terminal-exec
Recommends:     xdg-desktop-portal

%description
Luciole is a native Wayland file manager built in C++23 on the Noctalia UI
library. It provides local and remote browsing through GIO/GVfs, thumbnails,
archive support, an XDG desktop portal file chooser backend and a
freedesktop.org FileManager1 D-Bus service.

%prep
# GitHub branch archives extract into luciole-main/
%autosetup -n luciole-main

%build
just configure release %{_prefix}
meson configure build-release \
  -Dtests=disabled \
  -Dnative_optimizations=false \
  -Dbuild_revision=%{version}-%{snap_date}
just build release

%install
DESTDIR=%{buildroot} just install release

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/dev.noctalia.luciole.desktop
desktop-file-validate %{buildroot}%{_datadir}/applications/dev.noctalia.luciole-chooser.desktop

%files
%license %{_datadir}/licenses/luciole/LICENSE
%doc README.md PACKAGING.md SCOPE.md CONTRIBUTING.md
%{_bindir}/luciole
%{_datadir}/luciole/assets
%{_datadir}/dbus-1/services/dev.noctalia.luciole.FileManager1.service
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.luciole.service
%{_datadir}/xdg-desktop-portal/portals/luciole.portal
%{_datadir}/applications/dev.noctalia.luciole.desktop
%{_datadir}/applications/dev.noctalia.luciole-chooser.desktop
%{_datadir}/icons/hicolor/scalable/apps/dev.noctalia.luciole.svg
%{_datadir}/bash-completion/completions/luciole
%{_datadir}/zsh/site-functions/_luciole
%{_datadir}/fish/vendor_completions.d/luciole.fish

%changelog
%autochangelog
