Name:           librime
Version:        1.18.0
Release:        1.local%{?dist}
Summary:        Rime input method engine with locally built plugins
License:        BSD-3-Clause AND MIT
URL:            https://github.com/rime/librime
Source0:        librime-1.18.0-local.tar.gz

BuildRequires:  gcc-c++, cmake, ninja-build, boost-devel, yaml-cpp-devel
BuildRequires:  marisa-devel, leveldb-devel, opencc-devel, lua-devel
BuildRequires:  cargo, rust, gtest-devel

%global debug_package %{nil}

%description
Rime 1.18.0 built for this Fedora system with external plugin support.

%package devel
Summary:        Development files for librime
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and build metadata for librime.

%package tools
Summary:        Rime deployment and dictionary tools
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description tools
Command line deployment and dictionary tools supplied by librime.

%package lua
Summary:        Lua plugin for librime
License:        BSD-3-Clause
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description lua
Lua processors, translators and filters used by Rime Ice.

%package octagram
Summary:        Octagram grammar plugin for librime
License:        BSD-3-Clause
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description octagram
Grammar model support, including the Wanxiang grammar model.

%package ime-lm
Summary:        Chinese IME neural candidate reranking plugin for librime
License:        Apache-2.0
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description ime-lm
The upstream chinese-ime-lm filter plugin and Rust inference library.
Model weights are loaded separately from the Rime user data directory.

%prep
%autosetup -n librime-1.18.0

%build
cmake -S . -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=%{_prefix} \
  -DCMAKE_INSTALL_LIBDIR=%{_lib} \
  -DCMAKE_INSTALL_LIBEXECDIR=%{_libexecdir} \
  -DBUILD_MERGED_PLUGINS=OFF \
  -DENABLE_EXTERNAL_PLUGINS=ON \
  -DINSTALL_PRIVATE_HEADERS=ON \
  -DBUILD_TEST=ON \
  -DBUILD_TOOLS=OFF \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.10
cmake --build build --parallel 6

%check
ctest --test-dir build --output-on-failure
cargo test --release --locked --manifest-path vendor/chinese-ime-lm/reference/ffi/Cargo.toml --target-dir build/plugins/ime-lm/cargo

%install
DESTDIR=%{buildroot} cmake --install build

%files
%license LICENSE
%{_libdir}/librime.so.*

%files devel
%{_includedir}/*
%{_libdir}/librime.so
%{_libdir}/pkgconfig/rime.pc
%{_datadir}/cmake/rime/

%files tools
%{_bindir}/rime_*

%files lua
%license plugins/lua/LICENSE
%{_libdir}/rime-plugins/librime-lua.so

%files octagram
%license plugins/octagram/LICENSE
%{_libdir}/rime-plugins/librime-octagram.so

%files ime-lm
%license vendor/chinese-ime-lm/reference/LICENSE
%{_libdir}/rime-plugins/librime-ime-lm.so

%changelog
* Thu Dec 03 2026 Local build - 1.18.0-1.local
- Build Rime 1.18.0 with Lua, Octagram and chinese-ime-lm plugins.
