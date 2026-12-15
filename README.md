## slipstage

[![ci](https://github.com/slipstage/slipstage/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/slipstage/slipstage/actions/workflows/ci.yml)
[![container image](https://github.com/slipstage/slipstage/actions/workflows/image.yml/badge.svg?branch=main)](https://github.com/slipstage/slipstage/actions/workflows/image.yml)

- builds bootable linux desktop disks, called slips, from a `slipstage.yaml` file
- pushes them to a container registry

### distros

| distro | tags |
| --- | --- |
| debian | `lts`, `latest`, `devel` |
| ubuntu | `lts`, `latest`, `devel` |
| fedora | `latest`, `devel` |
| archlinux | `lts`, `latest`, `devel` |

### engines

- podman (default)
- docker

### references

- [uapi discoverable partitions](https://uapi-group.org/specifications/specs/discoverable_partitions_specification/): partition types that systemd finds without an fstab
- [uapi discoverable disk images](https://uapi-group.org/specifications/specs/discoverable_disk_image/): the disk image format and its media type
- [uapi unified kernel images](https://uapi-group.org/specifications/specs/unified_kernel_image/): the kernel and initrd in one efi file
- [uapi version format](https://uapi-group.org/specifications/specs/version_format_specification/): the characters a version can have
- [oci image spec](https://github.com/opencontainers/image-spec): the manifest a slip is pushed with
- [oci distribution spec](https://github.com/opencontainers/distribution-spec): the registry api used to push
- [oras](https://oras.land): pushing and pulling files as oci artifacts
- [systemd-repart](https://www.freedesktop.org/software/systemd/man/latest/systemd-repart.html): writes the disk
- [systemd-boot](https://www.freedesktop.org/software/systemd/man/latest/systemd-boot.html): the boot loader
- [buildkit](https://github.com/moby/buildkit): the build progress messages
- [zstd seekable format](https://github.com/facebook/zstd/blob/dev/contrib/seekable_format/zstd_seekable_compression_format.md): how a slip is compressed
- [snapcraft](https://github.com/canonical/snapcraft): the style of the yaml file
