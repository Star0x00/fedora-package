# YesPlayMusic, tracking the upstream v3.1.1 release tag.
#
# Since 3.x the application is a Flutter (Dart) desktop app rather than the
# old Electron one. Flutter is not packaged in Fedora, so the official stable
# SDK is used as a build tool. It is unpacked into %{_builddir} and never
# installed.
#
# The 1.5 GB SDK archive is fetched in %prep with curl resuming, because the
# usual source fetcher has no resume and gives up on a truncated connection.
# The COPR builder has network access: `flutter pub get` fetches pub.dev
# packages and `flutter precache` fetches the Linux engine artifacts.
#
# Only x86_64 is supported: upstream publishes no prebuilt Linux arm64 Flutter
# SDK, and its CI has to bootstrap one from a git checkout.

%global flutter_version 3.50.1
%global flutter_sha256 4ad17fc8462fbcef2ba19ff4a78c0a16b7147fde1add8578e267ea62cdb92678
%global flutter_url https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_%{flutter_version}-stable.tar.xz

# The upstream Linux bundle is self-contained and located through
# /proc/self/exe, so the executable stays inside %%{_libdir}/%%{name} and only
# a symlink is placed in %%{_bindir}.
%global appdir %{_libdir}/%{name}

# The bundle ships prebuilt engine libraries; do not try to generate debuginfo
# from the AOT snapshot.
%global debug_package %{nil}

Name:           yesplaymusic
Version:        3.1.1
Release:        1%{?dist}
Summary:        Desktop music player with a plugin system
License:        GPL-3.0-only
URL:            https://github.com/qier222/YesPlayMusic
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz

ExclusiveArch:  x86_64

BuildRequires:  binutils
BuildRequires:  clang
BuildRequires:  cmake
BuildRequires:  curl
BuildRequires:  git-core
BuildRequires:  gtk3-devel
BuildRequires:  mpv-devel
BuildRequires:  ninja-build
BuildRequires:  patchelf
BuildRequires:  pkgconf-pkg-config
BuildRequires:  unzip
BuildRequires:  webkit2gtk4.1-devel
BuildRequires:  which
BuildRequires:  xz
BuildRequires:  xz-devel

Requires:       mpv-libs
Recommends:     webkit2gtk4.1

%description
YesPlayMusic is a desktop music player for macOS, Windows and Linux. It
ships with no online music service: local music plays out of the box, and
online catalogs, playlists, lyrics, comments and similar features come from
sandboxed plugins. It provides album/artist library views, gapless playback,
ReplayGain, a 10-band equalizer, synced lyrics, MPRIS integration and an
optional MCP server for AI assistants.

%prep
# GitHub tag archives extract into YesPlayMusic-%{version}/
%autosetup -n YesPlayMusic-%{version}

FLUTTER_TARBALL=%{_builddir}/flutter_linux_%{flutter_version}-stable.tar.xz
if [ ! -f "$FLUTTER_TARBALL" ]; then
  for attempt in $(seq 1 20); do
    if curl -fL --retry 5 --retry-all-errors --retry-delay 5 \
        -C - -o "$FLUTTER_TARBALL" %{flutter_url}; then
      break
    fi
    sleep 5
  done
fi
echo "%{flutter_sha256}  $FLUTTER_TARBALL" | sha256sum -c -
tar -xf "$FLUTTER_TARBALL" -C %{_builddir}

%build
# Flutter drives clang/CMake itself; the hardened GCC/annobin specs injected by
# rpmbuild are not understood by every tool in that pipeline.
unset CFLAGS CXXFLAGS LDFLAGS

export PATH=%{_builddir}/flutter/bin:$PATH
export PUB_CACHE=%{_builddir}/pub-cache
export FLUTTER_SUPPRESS_ANALYTICS=true

# Flutter refuses to manage a git checkout it does not own, and the SDK
# unpacks without git metadata.
git config --global --add safe.directory %{_builddir}/flutter

flutter config --no-analytics
flutter --version
flutter precache --linux
flutter pub get
flutter build linux --release

%install
install -d %{buildroot}%{appdir}
cp -a build/linux/x64/release/bundle/. %{buildroot}%{appdir}/

# Flutter's plugin CMake files add the ephemeral build directory as a
# RUNPATH. Rewrite it to the bundle library directory, otherwise check-rpaths
# rejects the package and the path is dead at runtime anyway.
patchelf --set-rpath '$ORIGIN' \
  %{buildroot}%{appdir}/lib/libfile_selector_linux_plugin.so \
  %{buildroot}%{appdir}/lib/libmedia_kit_libs_linux_plugin.so

install -d %{buildroot}%{_bindir}
ln -s %{appdir}/yesplaymusic %{buildroot}%{_bindir}/yesplaymusic

install -Dpm 0644 linux/packaging/yesplaymusic.desktop \
  %{buildroot}%{_datadir}/applications/yesplaymusic.desktop
install -Dpm 0644 linux/packaging/yesplaymusic.png \
  %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/yesplaymusic.png

%files
%license LICENSE
%doc README.md CHANGELOG.md THIRD_PARTY_NOTICES.md
%{_bindir}/yesplaymusic
%{appdir}
%{_datadir}/applications/yesplaymusic.desktop
%{_datadir}/icons/hicolor/512x512/apps/yesplaymusic.png

%changelog
%autochangelog
