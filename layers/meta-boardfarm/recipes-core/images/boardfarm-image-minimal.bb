SUMMARY = "Boardfarm minimal image for board bring-up"
LICENSE = "MIT"

IMAGE_INSTALL = "packagegroup-boardfarm-minimal ${CORE_IMAGE_EXTRA_INSTALL}"

require common-image.inc
