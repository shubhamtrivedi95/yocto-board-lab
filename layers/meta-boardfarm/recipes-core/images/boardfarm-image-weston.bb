SUMMARY = "Boardfarm Weston image for display and graphics validation"
LICENSE = "MIT"

IMAGE_INSTALL = "packagegroup-boardfarm-weston ${CORE_IMAGE_EXTRA_INSTALL}"

require common-image.inc

inherit features_check

# Same requirements as packagegroup-boardfarm-weston
REQUIRED_DISTRO_FEATURES = "wayland opengl ${@oe.utils.conditional('VIRTUAL-RUNTIME_init_manager', 'systemd', 'pam', '', d)}"

# The weston feature also makes systemd boot into graphical.target
IMAGE_FEATURES += "weston hwcodecs"
IMAGE_FEATURES:append:development = " tools-debug tools-profile"

QB_MEM = "-m 512"
