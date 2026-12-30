SUMMARY = "Boardfarm console image for board bring-up and validation"
LICENSE = "MIT"

IMAGE_INSTALL = "packagegroup-boardfarm-cmdline ${CORE_IMAGE_EXTRA_INSTALL}"

require common-image.inc

IMAGE_FEATURES:append:development = " tools-debug tools-profile"
