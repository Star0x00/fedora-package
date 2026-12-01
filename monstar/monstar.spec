# Monstar, packaged from the upstream v1.4.1 release tag.
#
# Monstar is a Wayland terminal emulator built on libghostty. Its
# build.zig.zon pins ghostty, zig-wayland, z2d and iterm2-themes as git/URL
# dependencies, all of which Zig fetches over the network at build time (the
# COPR builder has network access, same as the ghostty spec in this repo).
#
# Linking against the vendored libghostty-vt pulls ghostty's source into the
# binary; upstream distributes it under MIT (see LICENSE).

Name:           monstar
Version:        1.4.1
Release:        1%{?dist}
Summary:        A Wayland terminal emulator built on libghostty

License:        MIT
URL:            https://github.com/rockorager/monstar
Source0:        https://github.com/rockorager/monstar/archive/refs/tags/v%{version}.tar.gz

# Monstar 1.1+ needs Zig >= 0.17, which needs LLVM 22.1.8. Fedora has only
# zig 0.16 (LLVM 21) and rawhide is on LLVM 23, so no system zig works.
# Fetch the official prebuilt compiler at build time instead (the COPR
# builder has network access, same as for Zig's build.zig.zon deps).
%global zig_version 0.17.0
%ifarch aarch64
%global zig_arch aarch64
%global zig_sha256 9e8d11661d4ae3bd57702a3832781e23ad151dde5798e16a5ccd503f65234ff8
%else
%global zig_arch x86_64
%global zig_sha256 1cbe9df9f27e6b78d14ccbca43b6703a404ef79ef1c463de901d7f088d4e2026
%endif
%global zig_url https://ziglang.org/download/%{zig_version}/zig-%{zig_arch}-linux-%{zig_version}.tar.xz

BuildRequires:  curl
BuildRequires:  tar
BuildRequires:  git-core
BuildRequires:  ncurses
BuildRequires:  ncurses-devel
BuildRequires:  pkgconf-pkg-config
BuildRequires:  vulkan-headers
BuildRequires:  pkgconfig(wayland-protocols) >= 1.45
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-cursor)
BuildRequires:  pkgconfig(xkbcommon)

# D-Bus, systemd and the desktop portals are only spoken to over the session
# bus at runtime and are never linked, so they are runtime deps, not build deps.

%description
Monstar is a fast, feature-rich Wayland terminal emulator built on
libghostty. It supports native Wayland with fractional scaling and IME,
Kitty graphics, OSC 8 hyperlinks, XDG desktop portals, D-Bus notifications,
light/dark theme tracking and bundled color schemes.

%prep
# Download the prebuilt Zig and verify it before unpacking into %%{_builddir}.
curl -fL --retry 3 -o zig.tar.xz %{zig_url}
echo "%{zig_sha256}  zig.tar.xz" | sha256sum -c -
tar -xf zig.tar.xz
# GitHub tag archives extract into monstar-<version>/
%autosetup -n monstar-%{version}

%build
export PATH=%{_builddir}/zig-%{zig_arch}-linux-%{zig_version}:$PATH
# Build and install in one step: DESTDIR redirects the install into the
# buildroot, --prefix controls the layout.
export ZIG_GLOBAL_CACHE_DIR=%{_builddir}/zig-cache
mkdir -p "$ZIG_GLOBAL_CACHE_DIR"
DESTDIR=%{buildroot} \
zig build \
  --build-id=sha1 \
  --prefix %{_prefix} \
  -Doptimize=ReleaseFast \
  -Dcpu=baseline \
  -Dstrip=false

%files
%license LICENSE
%doc README.md
%{_bindir}/monstar
%{_datadir}/applications/dev.rockorager.monstar.desktop
%{_datadir}/icons/hicolor/scalable/apps/dev.rockorager.monstar.svg
%{_datadir}/monstar/
%{_datadir}/doc/monstar/examples/50-monstar.conf
%{_datadir}/terminfo/m/monstar
%{_mandir}/man1/monstar.1
%{_mandir}/man5/monstar.5

%changelog
%autochangelog
