#!/bin/bash
# ───────────────────────────────────────
# OpenVPN GUI - Uninstall Script
# ───────────────────────────────────────

set -e

INSTALL_DIR="/opt/ovpn-gui"
DESKTOP_FILE="/usr/share/applications/ovpn-gui.desktop"

echo "╔════════════════════════════════════╗"
echo "║   OpenVPN GUI - حذف برنامه        ║"
echo "╚════════════════════════════════════╝"
echo ""

if [ "$EUID" -ne 0 ]; then
    echo "⚠  لطفاً با sudo اجرا کنید:"
    echo "   sudo bash uninstall.sh"
    exit 1
fi

echo "🗑️  در حال حذف فایل‌ها ..."

if [ -d "${INSTALL_DIR}" ]; then
    rm -rf "${INSTALL_DIR}"
    echo "   ✓  ${INSTALL_DIR} حذف شد"
fi

if [ -f "${DESKTOP_FILE}" ]; then
    rm -f "${DESKTOP_FILE}"
    echo "   ✓  ${DESKTOP_FILE} حذف شد"
fi

# Update desktop database
if command -v update-desktop-database &>/dev/null; then
    update-desktop-database /usr/share/applications/ 2>/dev/null || true
fi

# Clean up temp files
rm -f /tmp/ovpn_config_* /tmp/ovpn_auth_* 2>/dev/null || true

echo ""
echo "✅  برنامه با موفقیت حذف شد"
echo ""
