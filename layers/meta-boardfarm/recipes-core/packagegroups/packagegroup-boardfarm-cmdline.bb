SUMMARY = "Boardfarm command line package group"
DESCRIPTION = "Full command line environment with board validation and stress tools"
LICENSE = "MIT"

# Depends on the machine-specific packagegroup-boardfarm-minimal
PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = "\
    packagegroup-boardfarm-minimal \
    packagegroup-core-full-cmdline \
    htop \
    rt-tests \
    stress-ng \
    util-linux \
"
