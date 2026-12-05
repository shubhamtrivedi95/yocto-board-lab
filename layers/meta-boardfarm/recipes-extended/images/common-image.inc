# Shared content of Boardfarm images, based on core-image-full-cmdline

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

inherit core-image
