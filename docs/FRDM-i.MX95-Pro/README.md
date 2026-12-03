# FRDM i.MX95 Pro Board Documentation

## 1. Overview
- Board name: FRDM i.MX95 Pro (FRDM-IMX95-PRO)
- SoC / CPU: NXP i.MX 9596 (Rev. 2.0), Arm Cortex-A55 reported at 1.8 GHz
- Vendor / reference design: NXP Freedom development board
- Use case: Embedded Linux development, connectivity, and multimedia evaluation

## 2. Board Specifications
- Processor: NXP i.MX 95 application processor
- RAM: 16 GiB LPDDR5 (U-Boot reports 15.8 GiB)
- Storage: Onboard eMMC and microSD card slot
- Connectivity: Ethernet (enetc-0, enetc-1), USB, Wi-Fi/Bluetooth via M.2 module, GPIO, I2C/SPI/UART
- Power input: USB Type-C Power Delivery (USB PD) input
- Boot media: SD card or onboard eMMC

## 3. Yocto / Build Setup
- Machine name: imx95-19x19-lpddr5-frdm-pro
- Layers used: meta-freescale, meta-imx (meta-imx-bsp), meta-secure-core, and the shared Yocto layers from common.yaml
- Build command: ./run-kas.sh -- shell kas/boards/frdm-imx95-pro.yaml -c "bitbake -c cleanall core-image-full-cmdline && bitbake core-image-full-cmdline"
- Notes / custom configuration: Uses the Poky distro and the shared local configuration from the board YAML. The machine configuration is provided by meta-imx-bsp (imx95-19x19-lpddr5-frdm-pro.conf).

## 4. Flashing and Booting
- Image type: core-image-full-cmdline for the imx95-19x19-lpddr5-frdm-pro machine
- Flashing method: Write the generated image to an SD card or internal storage using the board’s supported flashing path
- Boot instructions: Insert boot media, power on the board, and use the serial console (`ttyACM0` on the host, `ttyLP0` on the target, 115200 baud) if necessary for troubleshooting
- Common issues: Boot device selection and flashing errors on the target storage medium

## 5. Validation
- Status: core-image-full-cmdline was generated successfully and booted successfully
- Tested images: core-image-full-cmdline
- Validation notes: Boot logs are available under the Validation/FRDM-iMX95-PRO directory. The boot log shows U-Boot bringing up Linux 6.18.20 on the NXP FRDM-IMX95-PRO platform from the SD card, with Poky 6.0 (Wrynose) reaching the login prompt.
- Known issues: U-Boot reports a bad environment CRC (default environment used) and a video link setup warning; neither prevents booting to the login prompt

## 6. References
- Vendor documentation: [Getting Started with the FRDM i.MX 95 Pro Development Board](https://www.nxp.com/document/guide/getting-started-with-the-frdm-i-mx-95-pro-development-board:GS-FRDM-IMX95-PRO)
- Board support files: kas/boards/frdm-imx95-pro.yaml, layers/meta-imx/meta-imx-bsp/conf/machine/imx95-19x19-lpddr5-frdm-pro.conf, layers/meta-freescale
- Related notes / links: Repository build instructions in README.md and validation logs in Validation/FRDM-iMX95-PRO


## 7. Flashing and SD boot recovery

This section explains how to flash the built FRDM i.MX95 Pro image to a microSD card and how to optionally program the onboard eMMC.

### 7.1 Locate the built image

After a successful build the artifacts are under:

```bash
build/boardfarm/images/imx95-19x19-lpddr5-frdm-pro/
```

Key files:

- `core-image-full-cmdline-imx95-19x19-lpddr5-frdm-pro.rootfs.wic.zst`
- `core-image-full-cmdline-imx95-19x19-lpddr5-frdm-pro.rootfs.wic.bmap`

Prefer using `bmaptool` with the `.bmap` file when available — it writes only used blocks and is faster.

### 7.2 Identify the host SD card device

Attach the microSD card to your host and discover the device path:

```bash
sudo dmesg | tail -n 20
lsblk
```

Note the new block device (for example `/dev/sdX`). Double-check the device path before writing — writing to the wrong device will destroy data.

### 7.3 Flash the microSD card (recommended: `bmaptool`)

From the workspace root:

```bash
pushd build/boardfarm/images/imx95-19x19-lpddr5-frdm-pro
sudo bmaptool copy --bmap core-image-full-cmdline-imx95-19x19-lpddr5-frdm-pro.rootfs.wic.bmap core-image-full-cmdline-imx95-19x19-lpddr5-frdm-pro.rootfs.wic.zst /dev/sdX
sudo sync
popd
```

- Replace `/dev/sdX` with the correct device for your SD card.
- `bmaptool copy` uses the `.bmap` to speed up and minimize writes.

Fallback (if `bmaptool` is not available):

```bash
pushd build/boardfarm/images/imx95-19x19-lpddr5-frdm-pro
zstd -dc core-image-full-cmdline-imx95-19x19-lpddr5-frdm-pro.rootfs.wic.zst | sudo dd of=/dev/sdX bs=4M conv=fsync status=progress
sudo sync
popd
```

### 7.4 Boot from microSD

Insert the flashed microSD card into the board, set the boot-mode switch SW1 [1:4] to `0011` to boot from SD Card, and power on. See the FRDM i.MX95 Pro getting started guide for switch settings:

[Getting Started with the FRDM i.MX 95 Pro Development Board](https://www.nxp.com/document/guide/getting-started-with-the-frdm-i-mx-95-pro-development-board:GS-FRDM-IMX95-PRO)

### 7.5 Safety notes

- Always validate the target device name with `lsblk` or `fdisk -l` before running write commands.
- Use `bmaptool` when possible — it's faster and reduces write size.
- Keep a serial console or JTAG access available for recovery if a flash operation fails.

Always validate the target device name and do not use these commands on the wrong device.
