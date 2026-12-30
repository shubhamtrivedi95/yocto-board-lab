# yocto-board-lab

A Yocto project repository for building Embedded Linux images across multiple development boards.

## Table of Contents

- [1. Overview](#1-overview)
- [2. Supported Boards](#2-supported-boards)
- [3. Upcoming Boards](#3-upcoming-boards)
- [4. Prerequisites](#4-prerequisites)
  - [4.1 Start the docker service](#41-start-the-docker-service)
  - [4.2 Add current user to the docker group](#42-add-current-user-to-the-docker-group)
  - [4.3 Run the hello world docker image](#43-run-the-hello-world-docker-image)
  - [4.4 SSH access for private repositories](#44-ssh-access-for-private-repositories)
- [5. Board Documentation](#5-board-documentation)
- [6. Build Instructions](#6-build-instructions)
  - [6.1 Option 1: Native `kas` build](#61-option-1-native-kas-build)
  - [6.2 Option 2: `kas-container` with `run-kas.sh`](#62-option-2-kas-container-with-run-kassh)
  - [6.3 Option 3: Custom Docker image](#63-option-3-custom-docker-image)
  - [6.4 BeagleBone Black](#64-beaglebone-black)
  - [6.5 BeagleY-AI](#65-beagley-ai)
  - [6.6 Raspberry Pi 5](#66-raspberry-pi-5)
  - [6.7 Radxa Zero 3W](#67-radxa-zero-3w)
  - [6.8 FRDM-iMX8M Plus](#68-frdm-imx8m-plus)
  - [6.9 FRDM-i.MX95 Pro](#69-frdm-imx95-pro)
  - [6.10 Arm QEMU (qemuarm)](#610-arm-qemu-qemuarm)
  - [6.11 Arm64 QEMU (qemuarm64)](#611-arm64-qemu-qemuarm64)
  - [6.12 Common BitBake commands](#612-common-bitbake-commands)
- [7. Running QEMU](#7-running-qemu)
- [8. Status Matrix](#8-status-matrix)
- [9. Notes](#9-notes)
- [10. Using `run-kas.sh` with shared downloads and sstate-cache](#10-using-run-kassh-with-shared-downloads-and-sstate-cache)
  - [10.1 Example: use existing pre-fetched downloads and sstate-cache](#101-example-use-existing-pre-fetched-downloads-and-sstate-cache)
  - [10.2 Example: populate the shared cache directory from the container](#102-example-populate-the-shared-cache-directory-from-the-container)
- [11. Backup and restore of downloads and sstate-cache](#11-backup-and-restore-of-downloads-and-sstate-cache)
  - [11.1 Backup](#111-backup)
  - [11.2 Restore](#112-restore)
- [12. Inspect a generated root filesystem image](#12-inspect-a-generated-root-filesystem-image)
- [13. Contributing](#13-contributing)
- [14. Security and CRA compliance](#14-security-and-cra-compliance)
  - [14.1 Track vulnerabilities with Dependency-Track](#141-track-vulnerabilities-with-dependency-track)

## 1. Overview

This repository provides Yocto build support, board metadata, and example commands for:

- BeagleBone Black
- BeagleY-AI
- Raspberry Pi 5

It also includes work-in-progress support for additional boards and planned BSP integrations.

The `boardfarm` distro and `boardfarm-image-minimal` are currently supported only for
`qemuarm`, `qemuarm64`, and FRDM-i.MX95 Pro. Other boards use their
board-specific configurations and images; Boardfarm support for them is not
yet available.

To reduce build times, builds can reuse a pre-populated `downloads` directory and `sstate-cache` instead of fetching sources and recompiling unchanged components. See [Backup and restore of downloads and sstate-cache](#11-backup-and-restore-of-downloads-and-sstate-cache).

## 2. Supported Boards

- BeagleBone Black
- BeagleY-AI
- Raspberry Pi 5
- FRDM-iMX8MP
- FRDM-i.MX95 Pro
- Radxa Zero 3W

## 3. Upcoming Boards

- Nvidia Jetson Orin Nano DevKit/Nvidia Jeston Orin Nano Module 8GB
- Radxa Rock 5T
- FRDM-iMX93
- MilkV Duo S

## 4. Prerequisites

The instructions assume a Linux host and are optimized for Ubuntu 26.04.

Install the required packages on Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv docker.io containerd bmap-tools
```

Validate docker support:

### 4.1 Start the docker service

```bash
sudo systemctl start docker
```

### 4.2 Add current user to the docker group

```bash
sudo groupadd docker
sudo usermod -aG docker $USER
newgrp docker
```

### 4.3 Run the hello world docker image

```bash
docker run hello-world
```

### 4.4 SSH access for private repositories

If any configured source repository requires SSH authentication, start an SSH agent on the host and add your key:

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
```

With `run-kas.sh`, use `--ssh-key` instead. The script adds the key to your running `ssh-agent` (or starts a temporary one and stops it on exit) and forwards the agent to the container:

```bash
./run-kas.sh --ssh-key ~/.ssh/id_ed25519 -- shell kas/boards/bbb.yaml
```

SSH-agent forwarding is only needed for private SSH repositories; public sources do not require it.

If a build fails because git cannot verify the server's identity (the "authenticity of host can't be established" prompt cannot be answered inside the container), pre-trust the host with `--ssh-known-host`. The script fetches the host key with `ssh-keyscan`, prints its fingerprint, and requires interactive confirmation. Verify each fingerprint against a trusted source (such as your Git provider's published fingerprints) before confirming. The option can be repeated and accepts `host:port`:

```bash
./run-kas.sh --ssh-key ~/.ssh/id_ed25519 --ssh-known-host github.com --ssh-known-host git.example.com:2222 -- shell kas/boards/bbb.yaml
```

Alternatively, `--ssh-accept-new-hosts` automatically trusts hosts seen for the first time. Learned host keys are persisted in `${XDG_CONFIG_HOME:-$HOME/.config}/yocto-board-lab/hostkeys/known_hosts`, so changed keys are rejected on later runs. This is convenient but less strict than verifying fingerprints yourself. Both options require `--ssh-key`.

If you already have trusted server keys in a `known_hosts` file, pass it with `--ssh-known-hosts-file` instead of fetching the entries again:

```bash
./run-kas.sh --ssh-key ~/.ssh/id_ed25519 --ssh-known-hosts-file ~/.ssh/known_hosts -- shell kas/boards/bbb.yaml
```

The script copies the file into a temporary SSH directory for the container. You can combine this option with `--ssh-known-host` to add separately verified hosts or `--ssh-accept-new-hosts` to persist first-seen hosts without changing your source file.

## 5. Board Documentation

Board-specific documentation for supported and in-progress targets is available under the docs folder:

- [Beaglebone-black](docs/Beaglebone-black/README.md)
- [BeagleY-AI](docs/BeagleY-AI/README.md)
- [FRDM-i.MX8MP](docs/FRDM-i.MX8MP/README.md)
- [FRDM-i.MX95 Pro](docs/FRDM-i.MX95-Pro/README.md)
- [Jetson-Orin-Nano](docs/Jetson-Orin-Nano/README.md)
- [MilkV-Duo-S](docs/MilkV-Duo-S/README.md)
- [Qemu-arm](docs/Qemu-arm/README.md)
- [Qemu-arm64](docs/Qemu-arm64/README.md)
- [Radxa-Rock-5T](docs/Radxa-Rock-5T/README.md)
- [Radxa-Zero-3W](docs/Radxa-Zero-3W/README.md)
- [Raspberry-Pi-5](docs/Raspberry-Pi-5/README.md)

## 6. Build Instructions

Choose one of the following build options. The examples below build the BeagleBone Black image; replace `kas/boards/bbb.yaml` with the configuration for another board as needed.

**Build workflow at a glance**

```mermaid
flowchart TD
    choose[Choose a build option]
    choose --> native[1. Native kas]
    choose --> wrapper[2. run-kas.sh]
    choose --> custom[3. Custom Dockerfile]
    custom --> wrapper
    native --> config[Board kas YAML]
    wrapper --> container[kas-container]
    container --> config
    config --> bitbake[BitBake builds the configured target]
    bitbake --> output[Image or SDK output]
```

**Build data flow**

```mermaid
flowchart LR
    user[Developer] --> native[Native kas]
    user --> wrapper[run-kas.sh]
    dockerfile[Optional Dockerfile] -->|--dockerfile| wrapper
    wrapper -->|build custom image if requested| image[Custom kas image]
    wrapper -->|invoke| container[kas-container]
    image -->|selected image| container
    native --> config[Board configuration]
    container --> config
    config --> bitbake[BitBake]
    bitbake -->|fetch| source[Source and Git repositories]
    source -->|source code| bitbake
    cache[Optional downloads and sstate cache] -->|normal reads| bitbake
    bitbake -->|master writes| cache
    sshkey[SSH key via agent] -. optional authentication .-> container
    hostkeys[known_hosts or accepted host key] -. optional server identity .-> container
    bitbake --> artifacts[Build images and SDK]
```

`normal` builds can reuse the shared downloads and sstate cache; `master` builds populate or refresh it. SSH inputs are only needed for private SSH repositories.

### 6.1 Option 1: Native `kas` build

This builds directly on the host and requires the Yocto build dependencies to be installed there.

```bash
sudo apt update
sudo apt install -y build-essential chrpath cpio debianutils diffstat file gawk gcc git iputils-ping libacl1 libcrypt-dev locales python3 python3-git python3-jinja2 python3-pexpect python3-pip python3-subunit socat texinfo unzip wget xz-utils zstd python3-venv
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Run the board's configured build target with `kas`:

```bash
MIRROR_DATA_PATH="$HOME/yocto/yocto_data" .venv/bin/kas build kas/boards/bbb.yaml
```

`MIRROR_DATA_PATH` is optional; when omitted, the project defaults to `$HOME/yocto_data`. The default `BUILD_TYPE` is `normal`, which reuses caches from this path when they exist. To populate or refresh the cache instead, prefix the command with `BUILD_TYPE=master`. For supported `boardfarm-image-minimal` machines, prefix the command with `IMAGE_VARIANT=development` to build a development image (root login with an empty password); the default is `production`.

### 6.2 Option 2: `kas-container` with `run-kas.sh`

This runs the build in the standard kas container, avoiding installation of Yocto build dependencies on the host. The script creates a Python virtual environment and installs `kas==5.4` automatically if needed. Docker must be installed and available to your user.

```bash
./run-kas.sh --shared-dir "$HOME/yocto/yocto_data" -- shell kas/boards/bbb.yaml -c "bitbake core-image-full-cmdline"
```

Omit `--shared-dir` if you do not want to persist or reuse the downloads and sstate cache on the host:

```bash
./run-kas.sh -- shell kas/boards/bbb.yaml -c "bitbake core-image-full-cmdline"
```

See [Using `run-kas.sh` with shared downloads and sstate-cache](#using-run-kassh-with-shared-downloads-and-sstate-cache) for the `normal` and `master` cache modes and other wrapper options.

### 6.3 Option 3: Custom Docker image

Use the repository's [board_farm.DockerFile](board_farm.DockerFile) to build a custom image based on the official kas 5.4 image. This preserves the entrypoint, UID/GID mapping, and SSH setup expected by `kas-container`, while retaining `/builder` as the builder user's home for the shared-cache mount.

```bash
./run-kas.sh --dockerfile board_farm.DockerFile --shared-dir "$HOME/yocto/yocto_data" -- shell kas/boards/bbb.yaml -c "bitbake core-image-full-cmdline"
```

`run-kas.sh` builds the image from the given Dockerfile (tagged `yocto-board-lab-custom` by default; change with `--image-name`, and set the build context with `--docker-context`) and runs `kas-container` with it. Custom images must implement the kas-container 5.4 image contract; extending the official kas 5.4 image is recommended. The same command works without `--shared-dir` if you do not need a shared cache.

The board-specific examples below use `run-kas.sh` (Option 2). For Option 1, replace the wrapper call with `.venv/bin/kas build <kas-file-path>`.
Only the FRDM-i.MX95 Pro, qemuarm, and qemuarm64 configurations below select
the `boardfarm` distro and `boardfarm-image-minimal`.

### 6.4 BeagleBone Black

```bash
./run-kas.sh -- shell kas/boards/bbb.yaml -c "bitbake -c cleanall core-image-full-cmdline && bitbake core-image-full-cmdline"
```

### 6.5 BeagleY-AI

```bash
./run-kas.sh -- shell kas/boards/beagley-ai.yaml -c "bitbake -c cleanall arago-base-image && bitbake arago-base-image"
```

### 6.6 Raspberry Pi 5

```bash
./run-kas.sh -- shell kas/boards/rpi5.yaml -c "bitbake -c cleanall core-image-full-cmdline && bitbake core-image-full-cmdline"
```

The Raspberry Pi configuration applies a compatibility patch for OE-Core's
runtime log parser. Kas skips patching a dirty `meta-raspberrypi` checkout, so
ensure the patch is present if you maintain local changes in that layer.

### 6.7 Radxa Zero 3W

```bash
./run-kas.sh -- shell kas/boards/radxa-zero-3w.yaml -c "bitbake -c cleanall core-image-full-cmdline && bitbake core-image-full-cmdline"
```

### 6.8 FRDM-iMX8M Plus

```bash
./run-kas.sh -- shell kas/boards/frdm-imx8mp.yaml -c "bitbake -c cleanall core-image-full-cmdline && bitbake core-image-full-cmdline"
```

### 6.9 FRDM-i.MX95 Pro

```bash
./run-kas.sh -- shell kas/boards/frdm-imx95-pro.yaml -c "bitbake -c cleanall boardfarm-image-minimal && bitbake boardfarm-image-minimal"
```

### 6.10 Arm QEMU (qemuarm)

```bash
./run-kas.sh -- shell kas/boards/qemuarm.yaml -c "bitbake -c cleanall boardfarm-image-minimal && bitbake boardfarm-image-minimal"
```

### 6.11 Arm64 QEMU (qemuarm64)

```bash
./run-kas.sh -- shell kas/boards/qemuarm64.yaml -c "bitbake -c cleanall boardfarm-image-minimal && bitbake boardfarm-image-minimal"
```

### 6.12 Common BitBake commands

Run these commands inside the `kas` shell for a supported Boardfarm machine to build or clean individual recipes, build the image, or create an SDK:

```bash
# Clean and rebuild a recipe
bitbake -c cleanall example && bitbake example

# Build the configured image
bitbake boardfarm-image-minimal

# Build an SDK for the configured image
bitbake -c populate_sdk boardfarm-image-minimal
```

Append `-f` to force a specific task to run instead of reusing cached results.
For other machines, substitute their configured image target shown above.

The board's SDK output directory is configured in [kas/common/common.yaml](kas/common/common.yaml) as `build/boardfarm/sdk/<machine>/`.

#### Image versions and release tags

The `boardfarm-image-minimal` artifact filename includes a Git-derived SemVer version.
Release tags in this repository follow these rules:

- Use `vMAJOR.MINOR.PATCH` for a final release, for example `v1.0.1`, or
  `vMAJOR.MINOR.PATCH-rc.N` for a release candidate, for example
  `v1.0.1-rc.1`. Components and the RC number are non-negative integers
  without leading zeroes. Other tag formats are ignored for image versioning.
- Tags must increase in SemVer precedence along Git ancestry. For a given
  version, `-rc.1` precedes `-rc.2`, and all RCs precede the final release.
  Multiple recognized tags on one commit are rejected, except for one RC and
  its matching final release tag; the final version is selected in that case.
- Keep tags immutable and create releases on a clean, linear release history.
  Do not move or delete published tags, or add tags retroactively to previously
  built history: doing so can change versions. Divergent branches and older
  checkouts are not globally ordered.
- Builds require complete Git history and at least one reachable recognized
  tag. The highest reachable tag by SemVer precedence is selected.

For example, after preparing the candidate commit, create and publish an
annotated tag:

```bash
git tag -a v1.0.1-rc.1 -m "Release candidate 1.0.1-rc.1"
git push origin v1.0.1-rc.1
```

Once ready, create the final tag on the candidate commit or a later commit:

```bash
git tag -a v1.0.1 -m "Release 1.0.1"
git push origin v1.0.1
```

Both annotated and lightweight tags are supported. At a tag, the image version
uses the tag without `v` plus `+g<8-character-commit-id>`. After `v1.0.0`,
untagged commits use the next patch version, such as `1.0.1-dev.2`. After
`v1.0.1-rc.1`, they use `1.0.1-rc.1.dev.2`; this is newer than `rc.1` and
older than `rc.2` and the final `1.0.1`. The development number counts commits
reachable from HEAD but not from the selected tag. The eight-character commit
prefix is not guaranteed to be unique.

The patch increment is provisional: it does not create a release tag or
require the next release to be a patch release. A later minor or major release
can be tagged instead, provided its version increases. The increment preserves
SemVer ordering along the release history: `1.0.0 < 1.0.1-dev.1 <
1.0.1-dev.2 < 1.0.1-rc.1 < 1.0.1`. Keeping the old version as
`1.0.0-dev.1` would make the new build older than `1.0.0`; using
`1.0.0+dev.1` would give it the same precedence because SemVer ignores build
metadata. The `dev` suffix describes Git history, not the image's development
or production variant.

Tracked or untracked changes add `.dirty` to the build metadata. SemVer ignores
build metadata for precedence, so dirty builds and builds from different
branches are not uniquely ordered by this scheme.
The image's `/etc/os-release` records the image basename in `IMAGE_ID`, the
same Git-derived version in `IMAGE_VERSION`, and the selected image variant in
`VARIANT_ID`. Builds outside kas must set `IMAGE_VARIANT` and include it in
`OVERRIDES`. These fields are added during root filesystem creation and may be
overwritten if the `os-release` package is upgraded. Image versioning does not
change package versions or prevent package `version-going-backwards` QA errors.

## 7. Running QEMU

To boot the QEMU-built image:

```bash
# Build the image first using kas-container
./run-kas.sh -- shell kas/boards/qemuarm.yaml -c "bitbake -c cleanall boardfarm-image-minimal && bitbake boardfarm-image-minimal"
# Run the image in qemu using kas command
kas -- shell kas/boards/qemuarm.yaml -c "runqemu qemuarm nographic slirp"
```

In the `runqemu` command:

- `nographic` disables the graphical display and uses the terminal for the QEMU
  console.
- `slirp` enables user-mode networking, so QEMU does not need a TAP device or
  root privileges. `runqemu` forwards host port `2222` to guest port `22` and
  host port `2323` to guest port `23` by default. Connect to a forwarded port
  on the host (for example, `ssh -p 2222 root@127.0.0.1`) if the corresponding
  service is running in the guest. Root login with an empty password is only
  enabled in development images (`./run-kas.sh --dev-image ...`).

## 8. Status Matrix

The earlier boot results below used the listed images. For qemuarm, qemuarm64,
and FRDM-i.MX95 Pro, the current Boardfarm configuration is new and those
earlier Poky boot results do not validate `boardfarm-image-minimal`.

| Status | Board                          | Image                     | Notes                                     |
|--------|--------------------------------|---------------------------|-------------------------------------------|
| ✅     | qemuarm                        | core-image-full-cmdline   | Successfully booted.                      |
| ✅     | qemuarm64                      | core-image-full-cmdline   | Successfully booted.                      |
| ✅     | Raspberry Pi 5                 | core-image-full-cmdline   | Successfully booted                       |
| ✅     | FRDM-iMX8MP                    | core-image-full-cmdline   | Successfully booted, AI Validation pending|
| ✅     | FRDM-i.MX95 Pro                | core-image-full-cmdline   | Successfully booted, AI Validation pending|
| ✅     | BeagleBone Black               | core-image-full-cmdline   | Successfully booted                       |
| ✅     | BeagleY-AI Rev-A               | arago-base-image          | Successfully booted, AI validation pending|
| ✅     | Radxa Zero 3W                  | core-image-full-cmdline   | Successfully booted                       |
| ⬜     | Radxa Rock 5T                  | core-image-full-cmdline   | RK3588 support evaluation                 |
| ⬜     | FRDM-iMX93                     | core-image-full-cmdline   | Waiting for hardware                      |
| ⬜     | MilkV Duo S                    | core-image-full-cmdline   | Vendor BSP review required                |
| ⬜     | NVIDIA Jetson Orin Nano DevKit | demo-image-base           | Image build complete successfully, boot up is pending    |

## 9. Notes

- Update `kas/boards/*.yaml` if you add or modify board support.
- Use `bitbake -c cleanall <image>` to ensure clean builds after recipe or layer changes.
- If you encounter missing dependencies, verify the current Yocto and KAS documentation for your host distribution.

## 10. Using `run-kas.sh` with shared downloads and sstate-cache

The wrapper script will create a Python virtual environment in `.venv` and install `kas==5.4` automatically if needed. It forwards the arguments after `--` directly to `kas-container`.

- Host networking is enabled by default. Pass `--no-host-network` before `--` to omit `--network host` from the container runtime arguments. Without host networking, reaching services forwarded by QEMU from the host may require additional container network or port-forwarding configuration.
- By default, the build runs at the same absolute path inside the container as on the host, so paths in the build output can be opened directly, for example by clicking them in the VS Code terminal. Pass `--no-host-paths` before `--` to build under `/work` instead. BitBake refuses to reuse a `TMPDIR` created under a different path, so remove the existing `build/tmp*` directories once when switching between the two modes, including when upgrading from a checkout that built under `/work`; the sstate cache is still reused.
- `--shared-dir <directory>` mounts the host directory at `/builder/yocto_data` inside the container.
- `--dev-image` exports `IMAGE_VARIANT=development` to the container. Without this option, `IMAGE_VARIANT=production` is used. For the three supported Boardfarm machines, development images enable root login with an empty password (`allow-root-login empty-root-password allow-empty-password`).
- `--build-type normal` is the default mode (used when `--build-type` is omitted) and does not require `--shared-dir` unless you want to reuse or persist caches on the host.
- `--build-type master` requires `--shared-dir` and is used when you want the container to read from and write to a host-side shared `downloads`/`sstate-cache` directory.

### 10.1 Example: use existing pre-fetched downloads and sstate-cache

If you already have the host cache in `$HOME/yocto/yocto_data`, run:

```bash
./run-kas.sh --shared-dir "$HOME/yocto/yocto_data" -- build kas/boards/bbb.yaml
```

This mounts the existing host cache into the container so the build can reuse it.

### 10.2 Example: populate the shared cache directory from the container

If you want the build to populate or update the shared host cache, run:

```bash
./run-kas.sh --build-type master --shared-dir "$HOME/yocto/yocto_data" -- build kas/boards/bbb.yaml
```

`--build-type master` makes the wrapper enforce the shared directory requirement and enables the build environment to persist downloads and `sstate-cache` to the host path.

## 11. Backup and restore of downloads and sstate-cache

The shared cache directory (`MIRROR_DATA_PATH`, containing `downloads` and `sstate-cache`) is wired up in [kas/common/common.yaml](kas/common/common.yaml). If `MIRROR_DATA_PATH` is not set it defaults to `${HOME}/yocto_data`.

How the build uses it:

- `BUILD_TYPE=normal` (default): if the directory exists, `own-mirrors` is enabled. Sources are fetched from `${MIRROR_DATA_PATH}/downloads/` (`SOURCE_MIRROR_URL`) and sstate objects from `${MIRROR_DATA_PATH}/sstate-cache/` (`SSTATE_MIRRORS`) before anything is downloaded or rebuilt. The directory is only read.
- `BUILD_TYPE=master`: `DL_DIR` and `SSTATE_DIR` point to `${MIRROR_DATA_PATH}/downloads` and `${MIRROR_DATA_PATH}/sstate-cache`, and mirror tarballs are generated, so the directory is populated or refreshed.

With `run-kas.sh`, the host directory given by `--shared-dir` is mounted at `/builder/yocto_data` in the container.

### 11.1 Backup

1. Populate or refresh the cache with a `master` build:

   ```bash
   ./run-kas.sh --build-type master --shared-dir "$HOME/yocto/yocto_data" -- build kas/boards/bbb.yaml
   ```

2. Archive the directory:

   ```bash
   cd "$HOME/yocto"
   zip -r yocto_data.zip yocto_data
   ```

### 11.2 Restore

> Note: Hosting for a shared `yocto_data.zip` archive is still pending. Until then, create the archive yourself as described in [Backup](#111-backup).

1. Copy `yocto_data.zip` to the target Linux host, then extract it under `$HOME/yocto`:

   ```bash
   cd "$HOME/yocto"
   unzip yocto_data.zip
   ```

2. Verify that the `downloads` and `sstate-cache` directories exist:

   ```bash
   ls -al "$HOME/yocto/yocto_data"
   ```

3. Build in `normal` mode against the restored cache.

   With `run-kas.sh`:

   ```bash
   ./run-kas.sh --shared-dir "$HOME/yocto/yocto_data" -- build kas/boards/bbb.yaml
   ```

   With a local `kas` install:

   ```bash
   export MIRROR_DATA_PATH=$HOME/yocto/yocto_data
   kas build kas/boards/bbb.yaml
   ```

## 12. Inspect a generated root filesystem image

1. `sudo mkdir -p /mnt/image/`  
   Create the mount point directory as root, including parent directories if needed.

2. `pushd build/boardfarm/images/radxa-zero-3w`  
   Change into the image output directory and save the previous location.

3. `sudo mount -o loop core-image-full-cmdline-radxa-zero-3w.rootfs.ext4 /mnt/image/`  
   Mount the `.ext4` rootfs image file to image using a loopback device.

4. `ls -al /mnt/image`  
   List the mounted filesystem contents in long format, including hidden files.

5. `popd`  
   Return to the original directory saved by `pushd`.

## 13. Contributing

Contributions are welcome. Please open issues or provide patches for:

- new board support
- BSP updates
- image configuration improvements
- build and runtime troubleshooting

## 14. Security and CRA compliance

| Document | Content |
| --- | --- |
| [CRA plan](docs/security/CRA-PLAN.md) | Phases for making Boardfarm ready for the EU Cyber Resilience Act (CRA) |
| [Security TODO](docs/security/security-todo.md) | SBOM, audit and network testing tasks |
| [CVE status](docs/security/CVE-STATUS.md) | Solved CVEs with the reason for each fix, and the CVEs that are still open |
| [CRA regulation (PDF)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202402847) | Download of Regulation (EU) 2024/2847 from EUR-Lex |

### 14.1 Track vulnerabilities with Dependency-Track

[Dependency-Track](https://dependencytrack.org/) is a web application that reads the CycloneDX files from a build. It lists every package in the image and shows newly published CVEs without a rebuild. It runs on your own machine and only needs Docker with Compose v2.

**1. Start it.** Download the official Compose file to a folder outside this repository, then start the application:

```bash
mkdir -p ~/dependency-track && cd ~/dependency-track
curl -LO https://dependencytrack.org/docker-compose.yml
docker compose up -d
docker compose ps
```

**2. Log in** at <http://localhost:8081> with user `admin` and password `admin`. You must choose a new password at the first login. The API server listens on <http://localhost:8080>. On a new installation, findings only appear after the vulnerability databases have been downloaded.

**3. Find the CycloneDX files.** Every `boardfarm` image build writes them to `build/boardfarm/images/<machine>/`:

| File | Content |
| --- | --- |
| `<image>-<machine>.rootfs.cyclonedx.bom.json` | SBOM: the packages in the image |
| `<image>-<machine>.rootfs.cyclonedx.vex.json` | VEX: the CVEs that Yocto already knows are patched or not applicable |

For example, the SBOM of the minimal production image for `qemuarm64` is `boardfarm-image-minimal-prod-qemuarm64.rootfs.cyclonedx.bom.json`.

**4. Upload them:**

1. Select **Projects > Create Project**. Use the image name as the project name and the image version as its version.
2. In the project, open **Components**, select **Upload BOM** and choose the `.bom.json` file.
3. Wait until the findings appear under **Audit Vulnerabilities**.
4. On the same tab, select **Apply VEX** and choose the `.vex.json` file.

Upload the VEX last. It only updates findings that already exist, so uploading it too early has no effect.

To upload the SBOM from the command line, first create a team and an API key under **Administration > Access Management > Teams**. The team needs the `BOM_UPLOAD` and `PROJECT_CREATION_UPLOAD` permissions. Then run this from the root of this repository:

```bash
# Set DT_API_KEY in your shell. Never commit the key.
curl -X POST http://localhost:8080/api/v1/bom \
  -H "X-Api-Key: $DT_API_KEY" \
  -F "autoCreate=true" \
  -F "projectName=boardfarm-image-minimal-prod-qemuarm64" \
  -F "projectVersion=<image version>" \
  -F "bom=@build/boardfarm/images/qemuarm64/boardfarm-image-minimal-prod-qemuarm64.rootfs.cyclonedx.bom.json"
```

**5. Stop it.** This keeps your data:

```bash
cd ~/dependency-track
docker compose down
```

To also delete all projects, findings and users, add `-v` to the last command.

**6. Update it.** The download replaces your existing Compose file, including any changes you made to it:

```bash
cd ~/dependency-track
curl -LO https://dependencytrack.org/docker-compose.yml
docker compose up -d
```

> **Local use only.** The database password in the Compose file is the public default `dtrack`, and both ports are only reachable from your own machine. Change the password and follow the [production guide](https://dependencytrack.github.io/docs/next/guides/administration/deploying-to-production/) before you give other people access.
