SUMMARY = "Boardfarm Weston package group"
DESCRIPTION = "Boardfarm command line environment with the Weston Wayland compositor"
LICENSE = "MIT"

# Depends on the machine-specific packagegroup-boardfarm-minimal
PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup features_check

# Same requirements as weston and weston-init
REQUIRED_DISTRO_FEATURES = "wayland opengl ${@oe.utils.conditional('VIRTUAL-RUNTIME_init_manager', 'systemd', 'pam', '', d)}"

RDEPENDS:${PN} = "\
    packagegroup-boardfarm-cmdline \
    packagegroup-core-weston \
"
