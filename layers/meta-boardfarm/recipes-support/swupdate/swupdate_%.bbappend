FILESEXTRAPATHS:prepend := "${THISDIR}/${BPN}:"
SRC_URI:append = " file://systemd.cfg"

DEPENDS:append = " systemd"