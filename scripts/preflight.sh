#!/usr/bin/env bash
# Read-only Linux migration assessment. Review output before sharing.
set -u

section() { printf '\n=== %s ===\n' "$1"; }

section 'OS AND KERNEL'
if [[ -r /etc/os-release ]]; then
  grep -E '^(ID|VERSION_ID|PRETTY_NAME)=' /etc/os-release
fi
uname -rm

section 'BOOT MODE'
if [[ -d /sys/firmware/efi ]]; then
  printf 'UEFI\n'
  if [[ -r /sys/firmware/efi/fw_platform_size ]]; then
    cat /sys/firmware/efi/fw_platform_size
  fi
else
  printf 'Legacy BIOS or EFI unavailable\n'
fi
if command -v mokutil >/dev/null 2>&1; then
  mokutil --sb-state 2>/dev/null || true
fi

section 'CPU AND MEMORY'
if command -v lscpu >/dev/null 2>&1; then
  LC_ALL=C lscpu | grep -E '^Model name:|^CPU\(s\):|^Architecture:'
fi
free -h

section 'GPU'
if command -v lspci >/dev/null 2>&1; then
  LC_ALL=C lspci -nnk | grep -A 3 -Ei 'VGA|3D controller|Display controller' || true
else
  printf 'lspci unavailable\n'
fi

section 'STORAGE'
lsblk -o NAME,SIZE,TYPE,FSTYPE
findmnt -no FSTYPE /
if command -v swapon >/dev/null 2>&1; then
  swapon --show=TYPE,SIZE,USED
fi

section 'DESKTOP'
printf 'Desktop: %s\nSession: %s\n' "${XDG_CURRENT_DESKTOP:-unknown}" "${XDG_SESSION_TYPE:-unknown}"

section 'VPN CLIENT INDICATORS'
if command -v rpm >/dev/null 2>&1; then
  rpm -qa | grep -Ei 'globalprotect|openconnect' || true
elif command -v pacman >/dev/null 2>&1; then
  pacman -Q | grep -Ei 'globalprotect|openconnect' || true
elif command -v dpkg-query >/dev/null 2>&1; then
  dpkg-query -W -f='${Package} ${Version}\n' | grep -Ei 'globalprotect|openconnect' || true
fi
for client in globalprotect gpclient gpauth openconnect; do
  if command -v "$client" >/dev/null 2>&1; then
    printf '%s: present\n' "$client"
  fi
done
printf '\nAssessment complete. No changes made. Review output before sharing.\n'
