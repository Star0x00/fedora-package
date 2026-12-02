# libcava, tracking the upstream 1.0.0 release tag.
#
# This is the library half of Cava, maintained in the LukashonakV/cava fork
# that Waybar >= 0.16.0 uses as its cava subproject. Only the shared library,
# headers and pkg-config file are built; the cava CLI itself is not packaged.
#
# Audio input backends are limited to ALSA, PulseAudio and PipeWire, which are
# the ones Waybar's loadable cava module expects. PortAudio, sndio, JACK and
# the SDL/ncurses outputs are disabled.
#
# Disable LTO: the library embeds shaders/config via inline .incbin asm with
# paths relative to the source tree, which breaks GCC's LTO wrapper (it
# assembles from /tmp).

%global _lto_cflags %{nil}

Name:           libcava
Version:        1.0.0
Release:        1%{?dist}
Summary:        Audio visualizer library used by Waybar's cava module

License:        MIT
URL:            https://github.com/LukashonakV/cava
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  iniparser-devel
BuildRequires:  meson
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(fftw3)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libpulse-simple)

%description
libcava is the shared library extracted from the Cava console audio
visualizer. It exposes the FFT and audio-processing core plus the ALSA,
PulseAudio and PipeWire input backends through the libcava API, and is used
by Waybar's cava module.

%prep
%autosetup -n cava-%{version}

%build
%meson \
    -Dbuild_target=lib \
    -Dcava_font=false \
    -Dasan=disabled \
    -Dtsan=disabled \
    -Dubsan=disabled \
    -Dinput_alsa=enabled \
    -Dinput_pulse=enabled \
    -Dinput_pipewire=enabled \
    -Dinput_portaudio=disabled \
    -Dinput_sndio=disabled \
    -Dinput_jack=disabled \
    -Doutput_sdl=disabled \
    -Doutput_sdl_glsl=disabled \
    -Doutput_ncurses=disabled
%meson_build

%install
%meson_install

%files
%license LICENSE
%doc README.md
%{_libdir}/libcava.so
%{_libdir}/libcava.so.1*
%{_includedir}/cava/
%{_libdir}/pkgconfig/libcava.pc

%changelog
%autochangelog
