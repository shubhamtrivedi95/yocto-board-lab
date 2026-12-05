"""Update image-specific os-release fields in a root filesystem."""

import re


def update_image_details(path, image_id, version, variant):
    if not image_id or not re.fullmatch(r"[a-z0-9._-]+", image_id):
        raise ValueError("Invalid os-release IMAGE_ID: %r" % image_id)
    if not version or not re.fullmatch(r"[a-zA-Z0-9.+-]+", version):
        raise ValueError("Invalid os-release IMAGE_VERSION: %r" % version)
    if variant not in ("development", "production"):
        raise ValueError("Invalid os-release VARIANT_ID: %r (expected development or production)" % variant)

    with open(path, "r+", encoding="utf-8") as release:
        lines = release.readlines()
        lines = [line for line in lines if not line.startswith(("IMAGE_ID=", "IMAGE_VERSION=", "VARIANT_ID="))]
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        lines.extend((
            'IMAGE_ID="%s"\n' % image_id,
            'IMAGE_VERSION="%s"\n' % version,
            'VARIANT_ID="%s"\n' % variant,
        ))
        release.seek(0)
        release.writelines(lines)
        release.truncate()
