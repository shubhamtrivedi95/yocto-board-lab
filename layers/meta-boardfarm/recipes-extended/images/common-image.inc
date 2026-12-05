# Shared content of Boardfarm images, based on core-image-full-cmdline
IMAGE_BASENAME:append:development = "-dev"
IMAGE_BASENAME:append:production = "-prod"

IMAGE_FEATURES:append = "ssh-server-openssh package-management"

# The development override is selected through IMAGE_VARIANT (see kas/common/common.yaml)
IMAGE_FEATURES:append:development = " allow-root-login empty-root-password allow-empty-password tools-debug tools-profile"

IMAGE_FEATURES:append:production = " read-only-rootfs"
IMAGE_INSTALL = "\
    packagegroup-core-boot \
    packagegroup-core-full-cmdline \
    dhcpcd \
    e2fsprogs-resize2fs \
    htop \
    os-release \
    rt-tests \
    stress-ng \
    swupdate \
    util-linux \
    ${CORE_IMAGE_EXTRA_INSTALL} \
"

IMAGE_INSTALL:append:beagley-ai = " \
    cc33xx-fw \
    kernel-module-cc33xx \
    kernel-module-cc33xx-sdio \
    kernel-module-mac80211 \
    kernel-module-cfg80211 \
    iw \
    wpa-supplicant \
    wifi-firstboot \
"

IMAGE_INSTALL:append:beaglebone-yocto = " zstd"
IMAGE_INSTALL:append:imx8mp-lpddr4-frdm = " zstd"

IMAGE_FSTYPES:prepend = "ext4 ext4.gz wic wic.zst "
IMAGE_FSTYPES:remove:qemuarm = "wic wic.zst"
IMAGE_FSTYPES:remove:qemuarm64 = "wic wic.zst"
QB_DEFAULT_FSTYPE = "ext4"

inherit core-image sem-version

python update_image_details() {
    import os
    import oe.path
    import boardfarm.os_release

    rootfs = d.getVar("IMAGE_ROOTFS")
    path = os.path.join(rootfs, d.getVar("sysconfdir").lstrip("/"), "os-release")
    path = oe.path.realpath(path, rootfs)
    boardfarm.os_release.update_image_details(
        path, d.getVar("IMAGE_BASENAME"), d.getVar("BOARDFARM_IMAGE_VERSION"), d.getVar("IMAGE_VARIANT")
    )
}

ROOTFS_POSTPROCESS_COMMAND += "update_image_details"
do_rootfs[vardeps] += "IMAGE_BASENAME BOARDFARM_IMAGE_VERSION IMAGE_VARIANT"
do_rootfs[file-checksums] += "${@bb.utils.which(d.getVar('BBPATH'), 'lib/boardfarm/os_release.py')}:True"

