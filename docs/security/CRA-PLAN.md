# Boardfarm: plan for a CRA-ready Linux distribution

Status: draft, 30 December 2026. Applies to the whole `yocto-board-lab` repository.

## 1. Goal

`yocto-board-lab` becomes a repository from which **anybody** can build Boardfarm for any board listed in the [README](../../README.md), and use it as the base of a product that meets the EU Cyber Resilience Act (CRA, Regulation (EU) 2024/2847).

The goal is met when:

1. Every board in the [README](../../README.md#2-supported-boards) runs the same distro, `boardfarm`, with the same security baseline (while considering board limitations).
2. Every release comes with a software bill of materials (SBOM), a vulnerability status, test results and a support end date.
3. An adopter can add their own application, keys and update server without changing Boardfarm itself.
4. An adopter can reuse the Boardfarm evidence in their own CRA technical documentation.

In this plan, an **adopter** is anyone who builds a product or project on Boardfarm.

### 1.1 Who is responsible for what

The CRA applies to products placed on the EU market, not to build systems. Boardfarm can make compliance much easier, but it cannot make an adopter's product compliant on its own.

| Topic | Boardfarm provides | The adopter who ships a product must |
| --- | --- | --- |
| Risk assessment | Threat model for the distro and each board | Adapt it to the product and its intended use |
| Secure defaults | Hardened production image | Keep them, and justify every change |
| Signing keys | Tools to create and use keys | Create, protect and back up **their own** keys |
| SBOM and vulnerabilities | SBOM, vulnerability status and advisories for Boardfarm images | Cover their own additions and check third-party components ([Article 13(5)](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#013.005)) |
| Updates | Fixes in tagged releases, and the update mechanism | Build, sign and deliver updates to their devices |
| Reporting | Runbook and templates | Notify the authorities ([Article 14](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_14)) |
| Technical file and CE marking | Templates and reusable evidence | Complete the file, sign the declaration, affix the mark |
| Support period | Published end dates for each board | Declare their own, normally at least five years |

### 1.2 Legal position

| Date | What applies |
| --- | --- |
| 11 September 2026 (**already in force**) | Manufacturers must report actively exploited vulnerabilities and severe incidents: early warning in 24 hours, notification in 72 hours, then a final report. |
| 11 December 2027 | Everything else, including the essential requirements in [Annex I](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_I) and CE marking |

- Boardfarm is a free community project. As long as it is not monetised, it is generally outside the CRA. Selling it or charging for a supported version changes that.
- The CRA only treats software as free and open-source if its licence lets everyone use, modify and redistribute it ([Article 3(48)](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_3)). The project's MIT licence does this ([section 9.2](#92-project-licence)).
- If Boardfarm itself is placed on the market, it is an operating system, which is an "important product" of Class I ([Annex III](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_III)). Free and open-source products in this class may self-assess if their technical documentation is public ([Article 32(5)](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#032.005)).
- Several boards need proprietary vendor firmware. Whether that affects the open-source status is a question for a lawyer.

This section is a working assumption, not legal advice.

## 2. Boards and target security levels

The boards have very different security hardware, so one promise for all of them would be false. Boardfarm defines three levels:

| Level | What it means |
| --- | --- |
| **1. Baseline** | Hardened defaults, SBOM, vulnerability handling, verified root filesystem and signed updates. Identical on every board. The bootloader is not anchored in hardware, so someone with physical access can replace it. |
| **2. Hardware-verified boot** | Level 1, plus the chip checks the bootloader against the adopter's key, whose hash is fused into the chip. |
| **3. Hybrid verified boot** | Level 2, but the chip requires both a classical and a post-quantum signature. |

The CRA does not name secure boot. It requires integrity protection appropriate to the risk. A Level 1 board can therefore still be a valid choice, if the product's risk assessment shows that physical tampering is not a relevant threat.

| Board | State today | Distro today | Boot security in the chip | Target | Wave |
| --- | --- | --- | --- | --- | --- |
| QEMU Arm, QEMU Arm64 | Boots | `boardfarm` | None (virtual) | Level 1, test platform only | 1 |
| FRDM-i.MX95 Pro | Boots with `poky` | `boardfarm`, not yet validated | ECDSA P-384 and ML-DSA | **Level 3** | 1 |
| FRDM-i.MX8M Plus | Boots | `poky` | Classical signatures (HABv4) | Level 2 | 2 |
| Raspberry Pi 5 | Boots | `poky` | RSA-2048 | Level 2 | 2 |
| BeagleBone Black | Boots | `poky` | **None.** The [boot log](../../Validation/BEAGLEBONE-BLACK/boot-up.log) shows a general-purpose AM335x, which cannot be upgraded. | Level 1 | 2 |
| BeagleY-AI | Boots | `arago` | RSA-4096. The [boot log](../../Validation/BEAGLEY-AI/boot-up.log) shows a chip that is ready for customer keys (HS-FS). | Level 2 | 3 |
| Radxa Zero 3W | Boots | `poky` | RSA-2048 or RSA-4096 | Level 1 first, then Level 2 | 3 |
| Radxa Rock 5T | Never validated | `boardfarm`, by default only | RSA-2048 or RSA-4096 | Level 2 | 4 |
| Jetson Orin Nano (devkit and 8 GB module) | Builds, never booted | `tegrademo` | RSA-3K, then UEFI Secure Boot | Level 2 | 4 |
| FRDM-iMX93 | Configuration only, hardware not available yet | `poky` | Classical signatures (AHAB) | Level 2 | 4 |
| Milk-V Duo S | No configuration yet | none | Not established | Decide after BSP review | 4 |

Post-quantum protection is not limited to the i.MX95. Update packages are checked in software, so **every** board can require hybrid update signatures ([Phase 5](#phase-5-verified-system-and-secure-updates)). Only the i.MX95 can do the same in the boot chip.

Boards that are not in the [README](../../README.md#2-supported-boards) are out of scope until they are added there.

**How the waves work.** [Phase 0](#phase-0-flashing-and-ota-updates) starts on Wave 1, and each other board gets OTA updates as soon as it runs `boardfarm`. Phases [1](#phase-1-project-foundation) to [3](#phase-3-known-contents-and-vulnerability-handling) cover all currently supported boards together, because people already use them. Phases [4](#phase-4-secure-defaults) to [8](#phase-8-evidence-and-first-cra-ready-release) are completed on Wave 1 first and then repeated for each later wave. QEMU comes first because it needs no hardware, and the i.MX95 because it is the first board that must be CRA ready.

## 3. Where the project stands

**Already in place:** Yocto 6.0 LTS with pinned layers; the `boardfarm` distro with minimal, command-line and Weston images; production and development variants; SBOMs in SPDX and CycloneDX 1.7 format, VEX files and `sbom-cve-check` reports in the build; the `meta-security` layer ([section 4.2](#42-what-meta-security-contributes)); QEMU test images; boot logs for eight boards.

**Gaps:**

| # | Gap | Boards | Phase |
| --- | --- | --- | --- |
| G1 | No update path. SWUpdate is installed, but there is no update package, no second system slot and no slot switching. Signature checking is off, so it would also accept an unsigned package. | All | [0](#phase-0-flashing-and-ota-updates), [5](#phase-5-verified-system-and-secure-updates) |
| G2 | Boards on `poky` cannot build their default image: SWUpdate needs systemd, which `poky` does not enable. A dry run fails for the FRDM-i.MX8M Plus and FRDM-iMX93. Raspberry Pi 5, BeagleBone Black and Radxa Zero 3W share this configuration. | Boards on `poky` | [0](#phase-0-flashing-and-ota-updates) |
| G3 | No contribution guide, security policy or CI. The [layer README](../../layers/meta-boardfarm/README) is still the empty template. | All | [1](#phase-1-project-foundation) |
| G4 | The NXP licence is accepted for every user in the shared configuration (`ACCEPT_FSL_EULA = "1"`). | All | [1](#phase-1-project-foundation) |
| G5 | Only the QEMU boards have booted a `boardfarm` image. The i.MX95 is configured for it, but its [boot log](../../Validation/FRDM-iMX95-PRO/boot-up.log) is from Poky. The other five supported boards still use reference or vendor distros. | All hardware boards | [2](#phase-2-one-distro-for-every-board) |
| G6 | `boardfarm` inherits Poky, which warns at every login that it is for testing and development only. It also brings in unneeded features (x11, nfs, 3g, nfc, zeroconf and others). | All | [2](#phase-2-one-distro-for-every-board) |
| G7 | CVE reports exist but nothing is triaged. The i.MX95 development image of 5 December has 4,161 unpatched entries, 4,074 of them in the kernel. Other boards are not measured. | All | [3](#phase-3-known-contents-and-vulnerability-handling) |
| G8 | No process for reports from outside, advisories or [Article 14](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_14). | All | [3](#phase-3-known-contents-and-vulnerability-handling) |
| G9 | All eight [boot logs](../../Validation/) show a root login without a password. The Jetson configuration enables this for every image. Production images have no defined way to create the first credential. | All | [4](#phase-4-secure-defaults) |
| G10 | No mandatory access control is enabled in the kernel, except on BeagleY-AI, where the vendor kernel includes it. KASLR is off on both NXP boards. `meta-security` is part of the build, but none of its protections are switched on yet ([section 4.2](#42-what-meta-security-contributes)). | Most | [4](#phase-4-secure-defaults) |
| G11 | BSP layers contain private signing keys that anyone can download. `meta-secure-core` uses its sample keys by default. | NXP, TI, Rockchip | [4](#phase-4-secure-defaults) |
| G12 | The root filesystem is not verified. Kernel support is only configured for `linux-yocto`. | All | [5](#phase-5-verified-system-and-secure-updates) |
| G13 | No board checks its bootloader against an adopter's key. | All hardware boards | [6](#phase-6-hardware-verified-boot) |
| G14 | No guide, template or key tooling for adopters. | All | [7](#phase-7-adopter-kit) |

## 4. Target design

```mermaid
flowchart BT
    BSP["Vendor BSP layers<br/>(NXP, TI, Raspberry Pi, Rockchip, NVIDIA)"] --> ADAPT
    ADAPT["Board adaptation<br/>kernel options, boot format, partition layout, signing method"] --> BASE
    BASE["Boardfarm baseline<br/>same policy, images, update system and checks on every board"] --> PROD
    PROD["Adopter's product layer<br/>application, keys, update server, branding"]
```

Four rules keep this maintainable:

1. **Security policy lives in the distro.** Board files only select hardware, never security settings.
2. **Production builds check themselves.** The build fails on an empty root password, a known public key, an unsigned artifact or an untriaged critical CVE.
3. **No private key is ever stored in the repository.** Development keys are generated on the user's own machine.
4. **An adopter never edits Boardfarm.** Everything they need to change goes into their own layer, so they can take security updates without merge conflicts.

### 4.1 Boot and update model

All boards use the same model:

| Part | Common solution | Differences between boards |
| --- | --- | --- |
| Bootloader check | Chip-specific | See [section 6](#6-work-for-each-board) |
| Kernel, device tree, initramfs | One signed bundle | FIT image with U-Boot; signed `boot.img` on Raspberry Pi; UEFI signatures on Jetson |
| Root filesystem | Read-only with dm-verity; the root hash is inside the signed bundle | None |
| Writable data | Separate encrypted partition, erased by a factory reset | Where the key is protected |
| Updates | SWUpdate, two slots, automatic fallback | How the bootloader switches slots |
| Update signature | Classical from [Phase 0](#phase-0-flashing-and-ota-updates), classical and post-quantum from [Phase 5](#phase-5-verified-system-and-secure-updates) | None |

### 4.2 What `meta-security` contributes

[`meta-security`](https://layers.openembedded.org/layerindex/branch/wrynose/layer/meta-security/) is maintained by the Yocto community, has a branch for our Yocto release, and is already pinned in [common.yaml](../../kas/common/common.yaml). It is useful for access control, a verified root filesystem, signed kernel modules and security testing. It does not provide updates, hardware-verified boot or vulnerability handling.

Including the layer is not enough. Today it only adds the eCryptfs module to the `linux-yocto` kernel, which Boardfarm does not need. The `qemuarm64` kernel has AppArmor, IMA and module signing switched off.

| Part of the layer | Decision | Reason | CRA [Annex I](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_I) | Phase |
| --- | --- | --- | --- | --- |
| [AppArmor](https://git.yoctoproject.org/meta-security/tree/recipes-mac/AppArmor?h=wrynose) | **Use** | Limits what a compromised service can do. Build it without its Python and Perl tools for production. | I(2)(d), (k) | [4](#phase-4-secure-defaults) |
| [`kernel-modsign`](https://git.yoctoproject.org/meta-security/tree/meta-integrity/classes/kernel-modsign.bbclass?h=wrynose) | **Use** | The kernel loads only modules signed with the adopter's key | I(2)(f) | [4](#phase-4-secure-defaults) |
| [Lynis](https://git.yoctoproject.org/meta-security/tree/recipes-compliance/lynis?h=wrynose) and `checksec` | **Use in a test image only** | Repeatable security audits. Lynis is GPLv3 and must not be in production images. | II(3) | [4](#phase-4-secure-defaults) |
| [`dm-verity-img`](https://git.yoctoproject.org/meta-security/tree/classes/dm-verity-img.bbclass?h=wrynose) and its initramfs | **Use** | Creates the hash data for the root filesystem and puts the root hash into the initramfs. A [BeagleBone Black example](https://git.yoctoproject.org/meta-security/tree/docs/dm-verity-beaglebone.txt?h=wrynose) is included. | I(2)(f) | [5](#phase-5-verified-system-and-secure-updates) |
| [IMA and EVM](https://git.yoctoproject.org/meta-security/tree/meta-integrity?h=wrynose) | Not by default | dm-verity already protects a read-only root filesystem. Useful if an adopter needs signed files on a writable partition. | I(2)(f) | n/a |
| [`meta-tpm`](https://git.yoctoproject.org/meta-security/tree/meta-tpm?h=wrynose) and [`meta-parsec`](https://git.yoctoproject.org/meta-security/tree/meta-parsec?h=wrynose) | Not by default | Only useful if an adopter adds a TPM or needs a common key interface | I(2)(e) | n/a |
| [`meta-hardening`](https://git.yoctoproject.org/meta-security/tree/meta-hardening?h=wrynose) | **Do not use, remove from the build** | It only works with its own `harden` distro, and its example image sets a publicly known password. Copy its useful SSH, login and file permission settings into Boardfarm. | I(2)(b) | [4](#phase-4-secure-defaults) |
| Intrusion detection and virus scanners | Do not use | More code, more CVEs and more memory use, with little benefit on a small, read-only system | I(2)(j) | n/a |

Three limits to plan for:

- **Vendor kernels are not covered.** The [kernel options of the layer](https://git.yoctoproject.org/meta-security/tree/recipes-kernel/linux?h=wrynose) only reach `linux-yocto`. Boardfarm must set the same options for the NXP, Raspberry Pi, TI and NVIDIA kernels.
- **The layer contains public private keys.** The [debug keys](https://git.yoctoproject.org/meta-security/tree/meta-integrity/data/debug-keys?h=wrynose) must be on the block list of the production build checks.
- **Two slots need the right dm-verity mode.** Append the hash data to the root filesystem. The separate hash mode finds partitions by IDs that change with every build, which does not fit fixed update slots.

### 4.3 Protecting the slot switching

Two update slots also create a weakness. Linux must be able to change a few bootloader settings, so an attacker with root access could use them to start a different or older system. The following rules limit this on boards that use U-Boot. Most of them come from Michael Opdenacker's talk [A/B Updates and Secure Boot](https://rootcommit.com/pub/conferences/2026/elce/a-b-updates-and-secure-boot/a-b-updates-and-secure-boot.pdf).

| Rule | How | Phase |
| --- | --- | --- |
| Use U-Boot's own boot counter instead of custom scripts | Enable [`CONFIG_BOOTCOUNT_LIMIT`](https://docs.u-boot.org/en/latest/api/bootcount.html) and `CONFIG_BOOTCOUNT_ENV`. U-Boot then counts only while `upgrade_available` is 1. | [0](#phase-0-flashing-and-ota-updates) |
| Always define `bootlimit` and `altbootcmd` | `altbootcmd` returns to the old slot. If it is missing, U-Boot opens its console when the limit is reached. | [0](#phase-0-flashing-and-ota-updates) |
| Let Linux change only the slot and the counters | With `CONFIG_ENV_WRITEABLE_LIST`, only the active slot, `bootcount` and `upgrade_available` can change. Every other setting, including the boot command, stays fixed. | [0](#phase-0-flashing-and-ota-updates) |
| Protect the kernel command line, but keep it updatable | U-Boot sets only `root=` and the console. The other options are [embedded in the kernel](https://docs.kernel.org/admin-guide/bootconfig.html) with `CONFIG_BOOT_CONFIG_EMBED`, so they are covered by its signature and the same kernel bundle works in both slots. | [0](#phase-0-flashing-and-ota-updates) |
| Never end in a U-Boot shell | Any boot script that fails can open one. Set `CONFIG_DISABLE_CONSOLE` in production, and end the boot scripts with a restart. | [4](#phase-4-secure-defaults) |
| Leave out the tools that change bootloader settings | Do not install `fw_setenv` and `fw_printenv` in production, because SWUpdate only needs the library. This slows an attacker down but does not stop one with root access. | [4](#phase-4-secure-defaults) |
| Do not accept a return to an old version | The other slot still holds an older system with a valid signature. Compare its version with a minimum version that Linux cannot lower. | [5](#phase-5-verified-system-and-secure-updates) |

Boardfarm differs from the talk in one point: the talk relies on the user to restart a device after a broken update, while Boardfarm uses a hardware watchdog, because many devices run unattended.

## 5. Phases

The phases are ordered by dependency and carry no durations, because there is no measured basis for them yet.

### Phase 0: Flashing and OTA updates

Goal: install a board once with a single command, and update it over the network from then on. A failed update never leaves the board unusable.

This phase comes first because every later phase changes the kernel, the root filesystem or the bootloader on real boards. Over-the-air (OTA) updates remove the need to rewrite an SD card for each change. The partition layout also has to be right early, because changing it later means installing the board again.

```mermaid
flowchart LR
    A[Build a signed<br/>update package] --> B[Write it to the<br/>inactive slot]
    B --> C[Restart into<br/>the new slot]
    C --> D{Healthy?}
    D -- Yes --> E[Keep the<br/>new version]
    D -- No --> F[Return to the<br/>old slot]
```

- [ ] **Unblock the builds.** Enable systemd for the boards that still use `poky`, until they move to `boardfarm` in [Phase 2](#phase-2-one-distro-for-every-board).
- [ ] **First installation:** add one flash script for all boards. It uses `bmaptool` for SD cards and NXP's [`uuu`](https://github.com/nxp-imx/mfgtools) for eMMC, and refuses to write to a disk that is in use.
- [ ] **Security review:** while implementing OTA, review David Gstir's talk [How Secure Is Your OTA Update Flow?](https://hosted-files.sched.co/osselceu2026/e8/security-researchers-view-on-ota-tools.pdf). Check each weakness it describes against our design, and add the missing protections and tests to this plan.
- [ ] **Partition layout:** boot firmware, two system slots that each hold a kernel and root filesystem, and one data partition. Reserve space for the dm-verity hash data and for larger future releases ([section 8](#8-support-periods)).
- [ ] **Persistent data:** keep settings, SSH host keys and the device identity on the data partition, so an update does not erase them.
- [ ] **Update package:** add a recipe that builds a `.swu` file for each image and board. Store the board name and version on the device, so it refuses a package for a different board.
- [ ] **Signatures from the first day:** switch on [signature checking in SWUpdate](https://sbabic.github.io/swupdate/signed_images.html), and sign with a development key that is generated on the user's own machine. [Phase 5](#phase-5-verified-system-and-secure-updates) adds the post-quantum signature.
- [ ] **Slot switching and fallback:** count boot attempts in the bootloader, confirm the new version only after a health check, and return to the old slot otherwise. Follow the rules in [section 4.3](#43-protecting-the-slot-switching). The table below lists the work for each board.
- [ ] **Update during development:** one command that builds, copies and installs the package on a development image over SSH. Keep SWUpdate's web server out of all images.
- [ ] **Update in the field:** the device asks an [Eclipse hawkBit](https://eclipse.dev/hawkbit/) server for updates over HTTPS, using SWUpdate's [Suricatta mode](https://sbabic.github.io/swupdate/suricatta.html). The production image needs no open port for this.
- [ ] **Documentation:** describe the first installation, an update and the recovery of a broken board for every board.

What slot switching needs on each board, based on the stored [boot logs](../../Validation/):

| Board | Today | Work needed |
| --- | --- | --- |
| QEMU Arm64, QEMU Arm | Starts the kernel directly, without a bootloader | Start U-Boot from a virtual disk, so that slots can be tested without hardware |
| FRDM-i.MX95 Pro, FRDM-i.MX8M Plus | U-Boot reads its settings from the SD card or eMMC, but none are stored yet | Store two copies of the settings and add the slot logic |
| BeagleBone Black | U-Boot reads its settings from a file in the boot partition, but none exists yet | Move the settings to a safe place with two copies, and add the slot logic |
| Radxa Zero 3W | U-Boot stores no settings. The layout already names the first slot `rootfsA`. | Enable stored settings, and add the second slot |
| BeagleY-AI | U-Boot stores no settings | Enable stored settings, then add the slots |
| Raspberry Pi 5 | The firmware starts the kernel without U-Boot | Use the firmware's own A/B mechanism, `tryboot` |

**Order:** QEMU Arm64, then FRDM-i.MX95 Pro, then the other supported boards.

**Done when:** QEMU Arm64 and the FRDM-i.MX95 Pro take two updates in a row over the network without anyone touching the SD card, and [tests T3, T6, T7 and T13](#72-acceptance-tests) pass on both. Each other board has to meet the same condition before it completes [Phase 2](#phase-2-one-distro-for-every-board).

### Phase 1: Project foundation

Goal: a repository that strangers can trust, build and contribute to.

- [x] Add a root `LICENSE` file (MIT, [section 9.2](#92-project-licence)).
- [ ] Add `CONTRIBUTING.md` and `SECURITY.md` with a private reporting contact.
- [ ] Remove the Rockchip loader binary from [`tools/radxa/`](../../tools/radxa/), because the project cannot license it. Document where to download it instead.
- [ ] Replace the template README in `meta-boardfarm`.
- [ ] Make vendor licences an explicit choice. Remove the global NXP acceptance and list each board's proprietary parts in its documentation.
- [ ] Set up CI: unit tests, a configuration check for every board file, QEMU builds with boot tests, and scheduled builds for the hardware boards.
- [ ] Write the threat model: assets, attackers (remote, local user, physical access, supply chain) and assumptions for each board.
- [ ] Record the decisions in [section 9.1](#91-decisions).

**Done when:** someone outside the project can clone the repository and build and boot a QEMU image using only the documentation, and CI is green.

### Phase 2: One distro for every board

Goal: all supported boards run `boardfarm` images.

- [ ] Make [`boardfarm.conf`](../../layers/meta-boardfarm/conf/distro/boardfarm.conf) a standalone distro configuration instead of inheriting Poky. List only the features that are needed.
- [ ] Switch BeagleBone Black, Raspberry Pi 5, FRDM-i.MX8M Plus and Radxa Zero 3W from `poky` to `boardfarm`, and add OTA updates to each one ([Phase 0](#phase-0-flashing-and-ota-updates)).
- [ ] Move BeagleY-AI from `arago` to `boardfarm`, keeping only the TI BSP layers.
- [ ] Reduce each board file to hardware settings, and move everything else to the shared configuration.
- [ ] Turn the board packages in [`core-image-full-cmdline.bbappend`](../../layers/meta-boardfarm/recipes-extended/images/core-image-full-cmdline.bbappend) into Boardfarm package groups, then remove the append.
- [ ] Boot every board, including the i.MX95, with the new image and replace the old logs. The current [i.MX8M Plus log](../../Validation/FRDM-i.MX8MP/boot-up.log) was made with a different machine name than the one now configured.

**Done when:** `boardfarm-image-minimal` and `boardfarm-image-cmdline` build, boot and update over the network on all eight supported boards, and the [README status table](../../README.md#8-status-matrix) reflects it.

### Phase 3: Known contents and vulnerability handling

Goal: for every board, know what is in the image, fix what matters and tell users about it.

- [ ] Move to current kernels and BSPs. For the NXP boards, evaluate [`wrynose-6.18.54-2.2.0`](https://github.com/nxp-imx/meta-imx/tree/wrynose-6.18.54-2.2.0), which contains 34 more stable kernel updates than the version in use.
- [ ] Follow upstream stable kernels on a fixed schedule, instead of waiting for vendor releases.
- [ ] Measure the CVE count for every board, and filter kernel entries by what is actually compiled.
- [ ] Triage the rest and record each decision with [`CVE_STATUS`](https://docs.yoctoproject.org/ref-manual/variables.html#term-CVE_STATUS). Store shared decisions once in the distro, and board-specific ones with the board. Replace the hand-written table of open CVEs in [CVE-STATUS.md](CVE-STATUS.md) with generated output, and keep the reasons for solved CVEs there.
- [ ] List the cryptography in each image in a CBOM (cryptography bill of materials). Generate it from the root filesystem with [`cbomkit-theia`](https://github.com/cbomkit/cbomkit-theia), and add by hand what the scanner cannot find: kernel cryptography, secure boot and OTA signing.
- [ ] Check the SBOM fields against the German guideline [BSI TR-03183-2](https://www.bsi.bund.de/dok/TR-03183-en).
- [ ] In CI, generate the SBOM and VEX on every build and validate them with [`cyclonedx-cli`](https://github.com/CycloneDX/cyclonedx-cli). Validate and sign the SBOM, VEX and CBOM of every release.
- [ ] Publish the SBOM, VEX and CBOM with every release, and re-scan released versions daily in [Dependency-Track](../../README.md#141-track-vulnerabilities-with-dependency-track).
- [ ] Publish advisories, and write the runbook for incoming reports and [Article 14](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_14) notifications. Rehearse it once.
- [ ] Publish a support table with an end date for each board ([section 8](#8-support-periods)).

**Done when:** every supported board has a published SBOM and no known exploitable vulnerability without a documented decision, and a test vulnerability has gone from report to released fix using only the runbook.

### Phase 4: Secure defaults

Goal: the production image is safe without extra configuration, and development access cannot ship by accident.

- [ ] Production images: no default password, no root login, SSH off or key-only, and no debug tools.
- [ ] Define how the first credential is created on a new device.
- [ ] Offer a production image without GPLv3 programs, for adopters who lock consumer devices ([section 9.2](#92-project-licence)). The minimal production image contains only one, `tar`, which BusyBox can replace. The command-line image contains many more.
- [ ] Apply one kernel hardening fragment to every kernel in use (`linux-yocto`, `linux-imx`, `linux-raspberrypi`, and the TI and NVIDIA kernels). Include AppArmor and signed modules from `meta-security` ([section 4.2](#42-what-meta-security-contributes)), lockdown and KASLR, and disable kexec, debugfs and eCryptfs.
- [ ] Write AppArmor profiles for every service that is reachable from the network, and for SWUpdate.
- [ ] Remove `meta-hardening` from the build, and copy its useful login, SSH and file permission settings into the distro.
- [ ] Add a default-deny firewall, service sandboxing, and security logging that the user can turn off.
- [ ] Lock the bootloader in production: no console, no USB or network boot, and protected settings ([section 4.3](#43-protecting-the-slot-switching)).
- [ ] Add the production build checks from [section 4](#4-target-design), including a block list of the publicly known keys in the BSP layers and in `meta-security`.
- [ ] **Audit image:** create a separate image with Lynis and `checksec`, so that they stay out of production images.
- [ ] **Audit on the device:** run [Lynis](https://cisofy.com/documentation/lynis/) in QEMU and on every board. Store `lynis.log` and `lynis-report.dat`, and use the first hardening index as the baseline. Skip tests that do not apply in a `custom.prf`, with a reason for each. Fix findings in the Yocto metadata, then run the audit again.
- [ ] **Firmware analysis:** set up [EMBA](https://github.com/e-m-b-a/emba) in a dedicated virtual machine. Scan the production image with the default profile, then try the system emulation profile. Compare the CVEs it finds with the VEX to remove false positives.
- [ ] **Binary hardening:** check PIE, RELRO and stack canaries with `checksec`.
- [ ] **Network tests:** scan all TCP ports and the common UDP ports of every board with [Nmap](https://nmap.org/). Write down why each open port is needed, and remove every service that is not. Check SSH with [`ssh-audit`](https://github.com/jtesta/ssh-audit), and any TLS service with [`testssl.sh`](https://testssl.sh/).
- [ ] **Automation:** run Lynis, Nmap and `ssh-audit` nightly in CI, and fail the pipeline if the hardening index drops below the baseline.
- [ ] Store all results, and document how to repeat each test.

**Done when:** the build checks run in CI for every board, and each open port and running service has a written reason.

### Phase 5: Verified system and secure updates

Goal: a device runs only an unmodified system, and the OTA updates from [Phase 0](#phase-0-flashing-and-ota-updates) are strong enough for products.

- [ ] Add dm-verity to every kernel, create the hash data with `dm-verity-img` from `meta-security`, and build the signed bundle described in [section 4.1](#41-boot-and-update-model).
- [ ] Encrypt the data partition from [Phase 0](#phase-0-flashing-and-ota-updates).
- [ ] Update [`meta-swupdate`](https://github.com/sbabic/meta-swupdate) to a version with the 2026.12 recipe. The pinned 2026.05 cannot enforce hybrid signatures.
- [ ] Require both a classical and a post-quantum signature on every update, on every board.
- [ ] Add a hardware watchdog, so that a system that hangs also returns to the old slot.
- [ ] Reject older versions, including a switch back to an older slot ([section 4.3](#43-protecting-the-slot-switching)). Raise the minimum version only after an update is confirmed, so that automatic fallback still works. Define an authorised way to roll back.
- [ ] Deliver updates over TLS 1.3 with a hybrid key exchange. Install security updates automatically by default, notify the user, and offer postponement and opt-out.
- [ ] Provide a factory reset that destroys the data key.

**Done when:** [tests T1 to T7 and T13](#72-acceptance-tests) pass on the wave's boards. This completes **Level 1**.

### Phase 6: Hardware-verified boot

Goal: the chip rejects a bootloader that the adopter did not sign.

- [ ] Give all boards one signing interface (`sign`, `verify`, `provision`), with a small backend for each chip family.
- [ ] Get three units of each board with a Level 2 or 3 target: one stays open, one is locked with development keys, and one is for rehearsing production provisioning. **Fusing is irreversible**, so these roles cannot be swapped later.
- [ ] Complete the board work in [section 6](#6-work-for-each-board).
- [ ] Write a provisioning script for each board that checks the chip revision and blank fuses first, and supports a dry run.
- [ ] Prove the result on a locked board. On most chips, a signed image also boots on an open board, so that proves nothing.

**Done when:** [tests T8 to T11](#72-acceptance-tests) pass for Level 2 boards, and [T12](#72-acceptance-tests) also passes for the i.MX95.

### Phase 7: Adopter kit

Goal: anybody can build a product on Boardfarm without help from the project.

- [ ] **Product layer template:** a small example layer with an application, branding, users and an update server address.
- [ ] **Key tool:** creates separate development and production keys, never overwrites existing ones, and supports hardware security modules where the chip's tools allow it.
- [ ] **Provisioning guide** for each board, with clear warnings about irreversible steps and lost keys.
- [ ] **Example update server** based on the hawkBit setup from [Phase 0](#phase-0-flashing-and-ota-updates), with a complete walkthrough from build to updated device.
- [ ] **CRA templates:** risk assessment, technical file ([Annex VII](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_VII)), user information ([Annex II](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_II)), EU declaration of conformity ([Annex V](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_V)), vulnerability policy and [Article 14](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_14) runbook.
- [ ] **Guide to staying current:** how to take a new Boardfarm release and ship it to devices.

```mermaid
flowchart LR
    A[Choose a board<br/>and level] --> B[Copy the<br/>layer template]
    B --> C[Create<br/>own keys]
    C --> D[Build the<br/>production image]
    D --> E[Provision<br/>devices]
    E --> F[Complete the<br/>CRA templates]
    F --> G[Ship updates]
    G --> G
```

**Done when:** a person who has not worked on Boardfarm takes a board from clone to a signed, updated product image using only the kit.

### Phase 8: Evidence and first CRA-ready release

Goal: every claim is backed by something a third party can check.

- [ ] Link every row of the matrix in [section 7.1](#71-requirements) to a test result or document for each board.
- [ ] Publish the Boardfarm technical file in the repository.
- [ ] Commission an independent penetration test of at least one Level 3, one Level 2 and one Level 1 board, as they become ready.
- [ ] Re-check the matrix against the final harmonised standards. [EN 304 626](https://cdn.standards.iteh.ai/samples/etsi/etsi-en-304-626-v1-0-1-2026-08-/ac67bc70aa164a448048aa2ba2f70861/etsi-en-304-626-v1-0-1-2026-08-.pdf) covers operating systems, and [EN 40000-1-3](https://piotrpolak.com/post/en-40000-1-3-approved) covers vulnerability handling.
- [ ] Before this and every later release, scan the production image with EMBA and the running device with [Greenbone/OpenVAS](https://greenbone.github.io/docs/latest/).
- [ ] Publish the release with signed images, SBOM, VEX, CBOM, test report and support dates.

**Done when:** an outside reviewer can follow each requirement to its evidence. The label "CRA ready" is given **per board**, and only after this step.

### Phase 9: New boards and long-term maintenance

- [ ] Bring the [Wave 4 boards](#2-boards-and-target-security-levels) through the checklist in [section 6.1](#61-checklist-for-every-board).
- [ ] Turn that checklist into the contribution rule for any new board.
- [ ] Release security updates regularly, separately from feature updates, and keep each one available for at least 10 years or the rest of the support period, whichever is longer.
- [ ] Prepare the move to the next Yocto and kernel LTS releases early enough for adopters to follow.

## 6. Work for each board

### 6.1 Checklist for every board

- [ ] Builds and boots `boardfarm` images from the pinned configuration
- [ ] Installs with the flash script, updates over the network and returns to the old slot after a failed update
- [ ] SBOM published and CVEs triaged
- [ ] Hardening fragment applied and security scans stored
- [ ] Verified root filesystem and hybrid-signed updates working
- [ ] Target level reached and proven on hardware
- [ ] Proprietary components and residual risks documented
- [ ] Support end date and a named maintainer

### 6.2 QEMU Arm and Arm64

The reference platform for everything that does not depend on hardware.

- Run the verified root filesystem, update, fallback and hardening tests here on every change.
- The images are for testing only and will never be labelled CRA ready.

### 6.3 FRDM-i.MX95 Pro: hybrid root of trust

The first hardware target. The chip checks boot containers signed with ECDSA P-384 and ML-DSA. NXP's own firmware on this board already carries both signatures.

- **Signing:** use NXP's [SPSDK](https://github.com/nxp-mcuxpresso/spsdk). Reuse the signing classes of [`meta-imx-secure`](https://github.com/embetrix/meta-imx-secure) at a reviewed commit. They are tested on the smaller FRDM-IMX95, so they must be ported to the Pro board.
- **Chain:** the boot containers, then an OS container holding the kernel bundle, all with both signatures. The root filesystem inherits this protection through its root hash.
- **Enforcement needs two settings.** The container flag `check_all_signatures` alone is not enough, because an attacker can supply a container without it. The `ELE_BOOT_CRYPTO` fuse must also require hybrid signatures. Its default is classical only, and the hybrid value is not public. **Request the i.MX 95 Security Reference Manual from NXP now.**
- **If NXP does not provide the value:** ship at Level 2 and describe the boot as "hybrid signed, classically enforced".
- **Key choice:** start with ML-DSA-65, compare ML-DSA-87 on the open board, and decide before fusing. The choice is permanent for each device.
- **Key slots:** there are four root key slots for the life of the device, and this chip revision has no subordinate keys. Keep two slots as offline spares.
- **Board hardening:** disable the System Manager debug monitor, which can write fuses. Remove the publicly known `CRT.key` that the U-Boot build copies to the output.
- **Residual risk:** NXP's V2X firmware container has only a classical signature.

### 6.4 FRDM-i.MX8M Plus

- Uses the same NXP layers and kernel as the i.MX95, so [Phase 0](#phase-0-flashing-and-ota-updates) and Phases [2](#phase-2-one-distro-for-every-board) to [5](#phase-5-verified-system-and-secure-updates) carry over with little change.
- Add HABv4 signing for the bootloader and the kernel bundle. This scheme is classical only.
- Protect the data key with the chip's security block or OP-TEE.
- Fix KASLR, which is disabled because the bootloader provides no seed.

### 6.5 Raspberry Pi 5

- The chip stores the hash of one RSA-2048 key. That key signs both the bootloader in EEPROM and the `boot.img` with kernel and initramfs.
- [`meta-raspberrypi`](https://github.com/agherzan/meta-raspberrypi) has no signing support, so Boardfarm must build and sign `boot.img`.
- Use the firmware's own [A/B boot mechanism](https://www.raspberrypi.com/documentation/computers/config_txt.html) (`tryboot`) to switch slots.
- The per-device disk secret is stored in the chip but protected only by software. Record this as a residual risk.

### 6.6 BeagleBone Black

- Stays at Level 1: this chip variant cannot verify its bootloader, and it cannot be converted.
- U-Boot can still verify the kernel bundle, which protects against remote changes and faulty updates, but not against someone who replaces U-Boot.
- Document clearly that the board is unsuitable where physical tampering matters.
- As the only 32-bit hardware board, it also needs its own check of update speed and memory use.

### 6.7 BeagleY-AI

- The largest distro change, because it currently builds TI's `arago` with a 6.12 kernel.
- Locking requires TI's [OTP Keywriter](https://software-dl.ti.com/tisci/esd/latest/6_topic_user_guides/key_writer.html) and an RSA-4096 key. TI lists elliptic-curve keys for other chips, but not for this family. Confirm access to the tool with TI first.
- Replace the public development key that `meta-ti` ships.
- Two key slots (primary and backup) allow one key change.

### 6.8 Radxa Zero 3W and Rock 5T

- Both chips store the hash of one RSA key. On the RK3588 (Rock 5T), the key can never be revoked or replaced, so its loss or theft is final.
- **Rock 5T:** open-source signing and fusing exists through [barebox](https://www.pengutronix.de/en/blog/2026-06-19-rk3588-secure-boot.html) and upstream OP-TEE. First create a proper machine definition, because the current one is for the Rock 5B, and then validate booting.
- **Zero 3W:** the public fusing tools are confirmed only for the RK3588. Reach Level 1 first, then investigate the RK3566.
- Replace the vendor's binary TF-A and OP-TEE with upstream versions where possible. The memory initialisation remains proprietary.

### 6.9 Jetson Orin Nano (devkit and 8 GB module)

- Boot the existing image first, then move from `tegrademo` to `boardfarm`, and remove the passwordless root login from the shared NVIDIA configuration.
- [`meta-tegra`](https://github.com/OE4T/meta-tegra) already supports bootloader signing, UEFI Secure Boot and redundant root filesystems. [NVIDIA's guide](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/SD/Security/SecureBoot/QuickStartOrin.html) uses RSA-3K keys, with up to three key hashes.
- The vendor kernel is based on Linux 6.8, which is no longer maintained upstream. Decide between relying on NVIDIA's fixes and using the Linux 6.18 option in `meta-tegra`.
- Much of the software is proprietary, so vulnerability information depends on NVIDIA.

### 6.10 FRDM-iMX93

- **Waiting for hardware.** Until a board is available, only build it in CI and label it "untested".
- **Target:** the regular FRDM-IMX93 (`imx93-11x11-lpddr4x-frdm`), not the FRDM i.MX 93W, which uses a different chip with built-in wireless.
- It uses the same NXP layers and kernel as the i.MX95, so [Phase 0](#phase-0-flashing-and-ota-updates) and Phases [2](#phase-2-one-distro-for-every-board) to [5](#phase-5-verified-system-and-secure-updates) carry over with little change.
- The signing tools are also shared with the i.MX95, but this chip has no post-quantum fuses. Level 2 is the highest possible level.

### 6.11 Milk-V Duo S

- No BSP is configured. Correct the [board document](../MilkV-Duo-S/README.md) first: it names the CV1800B, but this board uses the SG2000.
- Upstream kernel support was [still under review](https://lkml.rescloud.iu.edu/hypermail/linux/kernel/2606.1/14676.html) in mid-2026, and there is no official Yocto layer.
- **Decision point:** add the board only if a maintained kernel and rebuildable boot firmware exist. Otherwise mark it as experimental, without a CRA claim.

## 7. CRA requirements and tests

### 7.1 Requirements

Every row applies to every board. The identifiers come from the August 2026 draft of [EN 304 626](https://cdn.standards.iteh.ai/samples/etsi/etsi-en-304-626-v1-0-1-2026-08-/ac67bc70aa164a448048aa2ba2f70861/etsi-en-304-626-v1-0-1-2026-08-.pdf) and may change.

| CRA [Annex I](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_I) | Requirement | Draft [EN 304 626](https://cdn.standards.iteh.ai/samples/etsi/etsi-en-304-626-v1-0-1-2026-08-/ac67bc70aa164a448048aa2ba2f70861/etsi-en-304-626-v1-0-1-2026-08-.pdf) | How Boardfarm meets it | Phase |
| --- | --- | --- | --- | --- |
| I(1) | Security appropriate to the risk | n/a | Threat model, security level for each board | [1](#phase-1-project-foundation) |
| I(2)(a) | No known exploitable vulnerabilities | TR-NKEV | Triage, current kernels, release check | [3](#phase-3-known-contents-and-vulnerability-handling) |
| I(2)(b) | Secure by default, reset possible | TR-SDEF | Production image, factory reset | [4](#phase-4-secure-defaults), [5](#phase-5-verified-system-and-secure-updates) |
| I(2)(c) | Security updates, automatic by default | TR-SCUD | SWUpdate and hawkBit, notification, opt-out | [0](#phase-0-flashing-and-ota-updates), [5](#phase-5-verified-system-and-secure-updates) |
| I(2)(d) | Protection from unauthorised access | TR-AUTH | Credentials, AppArmor (`meta-security`), SSH policy | [4](#phase-4-secure-defaults) |
| I(2)(e) | Confidentiality of data | TR-CDST, TR-CDTX, TR-CRYP | Encrypted data partition, TLS 1.3 | [5](#phase-5-verified-system-and-secure-updates) |
| I(2)(f) | Integrity of software and data | TR-IDST, TR-IDTX | Verified root filesystem, signed kernel modules, signed updates, verified boot | [0](#phase-0-flashing-and-ota-updates), [4](#phase-4-secure-defaults), [5](#phase-5-verified-system-and-secure-updates), [6](#phase-6-hardware-verified-boot) |
| I(2)(g) | Data minimisation | TR-DMIN | No telemetry; record of stored data | [4](#phase-4-secure-defaults) |
| I(2)(h) | Availability of essential functions | TR-AVAI | Fallback slot, watchdog, resource limits | [0](#phase-0-flashing-and-ota-updates), [4](#phase-4-secure-defaults), [5](#phase-5-verified-system-and-secure-updates) |
| I(2)(i) | No harm to other devices | TR-MINI | Firewall, service limits | [4](#phase-4-secure-defaults) |
| I(2)(j) | Small attack surface | TR-SDEF, TR-ISOL | Reduced features, locked bootloader | [2](#phase-2-one-distro-for-every-board), [4](#phase-4-secure-defaults) |
| I(2)(k) | Limit the impact of incidents | TR-ISOL | Compiler hardening, KASLR, sandboxing | [4](#phase-4-secure-defaults) |
| I(2)(l) | Security logging, with opt-out | TR-LOGG | Audit log, persistent journal | [4](#phase-4-secure-defaults) |
| I(2)(m) | Secure deletion and transfer of data | TR-SCDL, TR-SDTR | Destroy the data key, documented export | [5](#phase-5-verified-system-and-secure-updates) |
| II(1) | SBOM | n/a | Published for each release and board | [3](#phase-3-known-contents-and-vulnerability-handling) |
| II(2), (7), (8) | Prompt, secure, free updates | TR-SCUD | Release process, update system | [0](#phase-0-flashing-and-ota-updates), [3](#phase-3-known-contents-and-vulnerability-handling), [5](#phase-5-verified-system-and-secure-updates) |
| II(3) | Regular testing | n/a | CI, scans (Lynis, EMBA, Nmap, OpenVAS), penetration test | [1](#phase-1-project-foundation), [4](#phase-4-secure-defaults), [8](#phase-8-evidence-and-first-cra-ready-release) |
| II(4) to (6) | Advisories, disclosure policy, contact | n/a | `SECURITY.md`, advisories | [1](#phase-1-project-foundation), [3](#phase-3-known-contents-and-vulnerability-handling) |

### 7.2 Acceptance tests

| Test | Action | Expected result | Level |
| --- | --- | --- | --- |
| T1 | Change one block of the root filesystem | Read fails, device restarts or falls back | 1 |
| T2 | Boot a modified kernel bundle | Bootloader refuses it | 1 |
| T3 | Install an unsigned update | Rejected | 1 |
| T4 | Install an update with either signature missing | Rejected | 1 |
| T5 | After a confirmed update: install an older, correctly signed update, or select the older slot from Linux | Rejected | 1 |
| T6 | Cut the power at random points during an update | Old or new version boots | 1 |
| T7 | Install a signed update that fails its health check | Falls back automatically | 1 |
| T8 | Boot an unsigned or modified bootloader | Chip refuses it | 2 |
| T9 | Boot a bootloader signed with a different key | Chip refuses it | 2 |
| T10 | Load an unsigned bootloader over USB recovery | Chip refuses it | 2 |
| T11 | Boot an older, signed bootloader, where the chip supports rollback protection | Chip refuses it | 2 |
| T12 | On the i.MX95: boot with a broken ECDSA signature, a broken ML-DSA signature, or a correct ECDSA signature only | Chip refuses all three | 3 |
| T13 | Change the boot command or the kernel command line from Linux | Bootloader ignores the change | 1 |

T8 to T12 must run on a **locked** board.

## 8. Support periods

An adopter's product placed on the market in December 2027 normally needs support until at least December 2032. No current base lasts that long:

| Component | Boards | Upstream support ends |
| --- | --- | --- |
| Yocto 6.0 (Wrynose) | All | April 2030 |
| Linux 6.18 | QEMU, BeagleBone Black, Raspberry Pi 5, NXP, Radxa | December 2028 |
| Linux 6.12 | BeagleY-AI | December 2028 |
| Linux 6.8 | Jetson (vendor kernel) | Ended May 2024; depends on NVIDIA |

Boardfarm must therefore plan upgrades to newer LTS releases **within** the support period, and the update system must be able to install them. The two-slot layout needs enough spare space for this from the start.

## 9. Decisions and risks

### 9.1 Decisions

[Phase 0](#phase-0-flashing-and-ota-updates) needs the update system and the update server. The other decisions are needed in [Phase 1](#phase-1-project-foundation).

| Decision | Recommendation |
| --- | --- |
| Is Boardfarm a free community project or a commercial offer? | **Decided:** free community project. Get legal advice before charging for anything. |
| Which licence does the project use? | **Decided:** MIT, see [section 9.2](#92-project-licence) |
| Who receives security reports, and who may sign releases? | At least two people for each |
| How long is each board supported? | Promise only what upstream support allows, and extend it when an LTS upgrade is proven |
| Which access control system? | AppArmor on all boards, because it is easier for adopters to extend than SELinux and `meta-security` already provides it |
| Which update system? | SWUpdate, because it is already in the images and can enforce hybrid signatures |
| Which update server? | Eclipse hawkBit, because it is open source and SWUpdate supports it directly |

### 9.2 Project licence

The project uses the [MIT licence](../../LICENSE), because the `meta-boardfarm` layer already uses it, OpenEmbedded metadata uses it too, and adopters can build closed or open products on it without extra conditions.

- The licence covers only the project's own files. Patches keep the licence of the software they change, and every package in an image keeps its own licence.
- Contributors confirm their right to contribute with a sign-off line (Developer Certificate of Origin). No separate contributor agreement is needed.
- Apache-2.0 is the alternative if an explicit patent grant becomes important.
- GPLv3 programs need attention on **locked consumer devices**. [Section 6 of the GPLv3](https://www.gnu.org/licenses/gpl-3.0.html#section6) requires the seller to give users what they need to install modified versions, which conflicts with Levels 2 and 3 unless users can get their own version accepted.

### 9.3 Main risks

| Risk | Response |
| --- | --- |
| Users read "CRA ready" as "my product is compliant" | State the split of responsibilities in the README and every release |
| Too many boards for the available maintainers | Work in waves; a board without a maintainer loses its label |
| Someone ships devices with public or development keys | Build checks, block list, keys generated locally |
| A faulty update leaves a board that does not start | Two slots with automatic fallback, power-cut tests, and a documented recovery with the flash script |
| The partition layout turns out to be too small | Reserve space in [Phase 0](#phase-0-flashing-and-ota-updates); changing the layout later means installing the board again |
| A wrong fuse value destroys a board | Dry runs, automatic checks, a spare unit |
| An adopter loses their signing key | Backup instructions and spare key slots where the chip has them |
| An adopter ships GPLv3 programs on a locked consumer device | Production image without GPLv3 programs, and a licence list with every release |
| Vendor kernels and firmware lag behind | Follow upstream stable kernels; publish the remaining risk for each board |
| CRA standards are still changing | Review the matrix every quarter |

## 10. Sources

**Checked in this repository:** board configurations, distro settings, boot logs, CVE output, SWUpdate configuration, bundled keys, NXP firmware signatures, and the pinned `meta-security` layer. No OTA update has been built or tested yet.

**Checked in the regulation:** [Regulation (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) ([download the PDF](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202402847)), Articles [3(48)](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_3), [13](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_13), [14](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#art_14), [32(5)](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#032.005) and Annexes [I](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_I), [II](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_II), [III](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_III), [V](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_V) and [VII](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng#anx_VII).

**Vendor and project documentation:**

- Raspberry Pi: [security architecture](https://www.raspberrypi.com/documentation/security/security-architecture.html) and [A/B boot settings](https://www.raspberrypi.com/documentation/computers/config_txt.html)
- TI: [OTP Keywriter](https://software-dl.ti.com/tisci/esd/latest/6_topic_user_guides/key_writer.html), and a [forum answer on the AM335x](https://e2e.ti.com/support/processors-group/processors/f/processors-forum/1453183/am3358-secure-boot)
- NVIDIA: [Jetson Orin secure boot guide](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/SD/Security/SecureBoot/QuickStartOrin.html)
- Rockchip: [Pengutronix on RK3588 secure boot](https://www.pengutronix.de/en/blog/2026-06-19-rk3588-secure-boot.html), and the [barebox manual](https://www.barebox.org/doc/2026.06.1/_sources/boards/rk35xx.rst.txt)
- NXP: [hybrid signing note](https://community.nxp.com/t5/Multi-Source-Translation-Content/2377244-en-US/ta-p/2386026?profile.language=en), [SPSDK](https://github.com/nxp-mcuxpresso/spsdk), and [Embetrix on i.MX95](https://embetrix.com/2026/12/08/sec-boot-pqc)
- NXP boards: [FRDM-IMX93](https://www.nxp.com/part/FRDM-IMX93) and [i.MX 93W](https://www.nxp.com/products/IMX93W)
- Licences: [GPLv3, section 6](https://www.gnu.org/licenses/gpl-3.0.html#section6)
- SWUpdate: [documentation](https://sbabic.github.io/swupdate/overview.html), [hybrid update signatures](https://embetrix.com/2026/09/02/swupdate-post-quantum-cryptography/)
- meta-security: [layer index](https://layers.openembedded.org/layerindex/branch/wrynose/layer/meta-security/) and [source](https://git.yoctoproject.org/meta-security/?h=wrynose)
- A/B updates: [A/B Updates and Secure Boot](https://rootcommit.com/pub/conferences/2026/elce/a-b-updates-and-secure-boot/a-b-updates-and-secure-boot.pdf), Michael Opdenacker (Root Commit), Embedded Linux Conference Europe 2026. The U-Boot and kernel settings from this talk were checked in the sources of U-Boot 2026.04 and Linux 6.18, but not yet tried on a board.
- Milk-V: [Duo S kernel patches under review](https://lkml.rescloud.iu.edu/hypermail/linux/kernel/2606.1/14676.html)

**Secondary sources, to be confirmed before relying on them:**

- [Commission guidance on open source and the CRA](https://www.headlesslaw.com/cra/level-3/guidelines/commission-c-2026-5252-cra-application-guidance), third-party copy
- [Status of harmonised standards](https://craevidence.com/cra-compliance/harmonised-standards-status)
- [EN 304 626 draft](https://cdn.standards.iteh.ai/samples/etsi/etsi-en-304-626-v1-0-1-2026-08-/ac67bc70aa164a448048aa2ba2f70861/etsi-en-304-626-v1-0-1-2026-08-.pdf), contents page only
- [EN 40000-1-3](https://piotrpolak.com/post/en-40000-1-3-approved), report on its approval in December 2026
- Support dates: [Linux](https://endoflife.date/linux), [Yocto](https://endoflife.date/yocto)
