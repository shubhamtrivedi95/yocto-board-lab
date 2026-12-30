SUMMARY = "Boardfarm minimal package group"
DESCRIPTION = "Packages required to boot, reach and update a Boardfarm board"
LICENSE = "MIT"

# The dependencies include machine-specific packages. This must be set before
# inheriting packagegroup, which otherwise defaults to allarch.
PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = "\
    packagegroup-core-boot \
    dhcpcd \
    e2fsprogs-resize2fs \
    os-release \
    swupdate \
"

RDEPENDS:${PN}:append:beagley-ai = " \
    cc33xx-fw \
    kernel-module-cc33xx \
    kernel-module-cc33xx-sdio \
    kernel-module-mac80211 \
    kernel-module-cfg80211 \
    iw \
    wpa-supplicant \
    wifi-firstboot \
"

RDEPENDS:${PN}:append:beaglebone-yocto = " zstd"
RDEPENDS:${PN}:append:imx8mp-lpddr4-frdm = " zstd"
