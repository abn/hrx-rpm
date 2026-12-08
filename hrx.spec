%global debug_package %{nil}

Name:           hrx
Version:        0.3.0
Release:        8%{?dist}
Summary:        Hip Runtime Extended (HRX) runtime for AMD NPU and GPU

License:        Apache-2.0 WITH LLVM-exception
URL:            https://github.com/ROCm/hrx-system
Source0:        %{name}-%{version}.tar.gz
Patch0:         0001-fix-amdgpu-hal-build-and-rocr-multi-signal-sync.patch

BuildRequires:  gcc-c++
BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  llvm
BuildRequires:  rocm-clang
BuildRequires:  rocm-lld
BuildRequires:  rocm-llvm
BuildRequires:  rocm-runtime-devel
BuildRequires:  aqlprofile-devel
BuildRequires:  cmake >= 3.26
BuildRequires:  ninja-build
BuildRequires:  python3
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  libdrm-devel
BuildRequires:  systemd-devel

Provides:       libhrx = %{version}-%{release}

%description
HRX (Hip Runtime Extended) is a collection of minimal runtime components
providing low-latency, high-performance integration across AMD NPU, GPU,
and CPU hardware architectures.

%package devel
Summary:        Development headers and CMake configuration for HRX
Requires:       %{name}%{?_isa} = %{version}-%{release}
Provides:       libhrx-devel = %{version}-%{release}
Provides:       %{name}-devel = %{version}-%{release}

%description devel
Development headers, static interface definitions, and CMake targets for
compiling applications against the HRX runtime API.

%package -n hrx-hip
Summary:        HIP compatibility runtime layer powered by HRX
Requires:       %{name}%{?_isa} = %{version}-%{release}
Provides:       libamdhip64 = %{version}-%{release}

%description -n hrx-hip
HIP (Heterogeneous-Compute Interface for Portability) drop-in compatibility
layer implemented on top of the HRX streaming runtime.

%prep
%autosetup -n %{name}-%{version} -p1

%build
export CC=clang
export CXX=clang++
%cmake -S hrx-system -B %{_vpath_builddir} \
    -GNinja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_LIBDIR=%{_lib} \
    -DBUILD_SHARED_LIBS=OFF \
    -DLIBHRX_BUILD=ON \
    -DLIBHRX_BUILD_HIP_BINDING=ON \
    -DIREE_HAL_DRIVER_AMDGPU=ON \
    -DIREE_HAL_DRIVER_AMDXDNA=ON \
    -DIREE_BUILD_TESTS=OFF \
    -DIREE_BUILD_BENCHMARKS=OFF \
    -DLOOM_BUILD=OFF \
    -DIREE_ENABLE_WERROR_FLAG=OFF

%cmake_build

%install
DESTDIR=%{buildroot} cmake --install %{_vpath_builddir} --component HrxPublicDist

# Isolate HIP compatibility library to avoid file conflict with official rocm-hip
mkdir -p %{buildroot}%{_libdir}/hrx
mv %{buildroot}%{_libdir}/libamdhip64.so* %{buildroot}%{_libdir}/hrx/

%files
%license hrx-system/LICENSE
%doc hrx-system/README.md
%{_bindir}/hrx-info
%{_libdir}/libhrx.so.0*

%files devel
%{_includedir}/hrx/
%{_libdir}/libhrx.so
%{_libdir}/cmake/hrx/

%files -n hrx-hip
%dir %{_libdir}/hrx
%{_libdir}/hrx/libamdhip64.so.*
%{_libdir}/hrx/libamdhip64.so

%changelog
* Tue Dec 08 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-8
- feat(hrx): update hrx-system to 1cd2913922 (arun.neelicattu@gmail.com)

* Tue Sep 15 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-7
- feat(hrx): update hrx-system to 2026.09.15 release
  (arun.neelicattu@gmail.com)

* Thu Sep 03 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-6
- fix(amdxdna): accept historical FastFlowLM HOST_LOCAL device-visible BO
  allocations (arun.neelicattu@gmail.com)

* Thu Sep 03 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-5
- fix(amdgpu): fall back to native execution mode when PM4 emulation query
  fails on APU iGPU (arun.neelicattu@gmail.com)

* Thu Sep 03 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-4
- feat(spec): enable AMDXDNA NPU driver and rebase synchronization patch
  (arun.neelicattu@gmail.com)

* Mon Aug 17 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-3
- feat(spec): enable AMDGPU HAL driver with ROCm toolchain and synchronization
  fixes (arun.neelicattu@gmail.com)

* Mon Aug 17 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-2
- fix(spec): isolate libamdhip64.so to /usr/lib64/hrx to avoid conflict with
  rocm-hip (arun.neelicattu@gmail.com)

* Mon Aug 17 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.3.0-1
- feat(hrx): update submodule to upstream v0.3.0 and bump version to 0.3.0
  (arun.neelicattu@gmail.com)

* Mon Aug 17 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.1.0-1
- new package built with tito

* Mon Aug 17 2026 Arun Babu Neelicattu <arun.neelicattu@gmail.com> 0.1.0-1
- Initial packaging of HRX (ROCm/hrx-system)
