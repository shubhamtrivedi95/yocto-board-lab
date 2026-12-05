BB_DONT_CACHE = "1"

python () {
    import os
    import boardfarm.sem_version

    class_file = bb.utils.which(d.getVar("BBPATH"), "classes/sem-version.bbclass")
    if not class_file:
        bb.fatal("Cannot locate sem-version.bbclass in BBPATH")
    layer_dir = os.path.dirname(os.path.dirname(class_file))
    try:
        version = boardfarm.sem_version.image_version(layer_dir)
    except boardfarm.sem_version.VersionError as exc:
        bb.fatal("Cannot determine Boardfarm image version: %s" % exc)
    d.setVar("BOARDFARM_IMAGE_VERSION", version)
}

IMAGE_VERSION_SUFFIX = "-${BOARDFARM_IMAGE_VERSION}"