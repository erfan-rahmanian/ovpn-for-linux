#!/bin/bash
# ───────────────────────────────────────
# OpenVPN GUI - Install Script
# ───────────────────────────────────────

set -e

INSTALL_DIR="/opt/ovpn-gui"
DESKTOP_FILE="/usr/share/applications/ovpn-gui.desktop"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "╔════════════════════════════════════╗"
echo "║   OpenVPN GUI - نصب برنامه        ║"
echo "╚════════════════════════════════════╝"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "⚠  لطفاً با sudo اجرا کنید:"
    echo "   sudo bash install.sh"
    exit 1
fi

# Check dependencies
echo "🔍  بررسی پیش‌نیازها ..."
if ! command -v openvpn &>/dev/null; then
    echo "❌  openvpn یافت نشد. نصب کنید: sudo apt install openvpn"
    exit 1
fi

if ! python3 -c "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk" 2>/dev/null; then
    echo "❌  GTK3 Python bindings یافت نشد. نصب کنید: sudo apt install python3-gi gir1.2-gtk-3.0"
    exit 1
fi

echo "✅  همه پیش‌نیازها موجود هستند"
echo ""

# Install
echo "📦  در حال نصب به ${INSTALL_DIR} ..."
mkdir -p "${INSTALL_DIR}"
cp "${SCRIPT_DIR}/ovpn_gui.py" "${INSTALL_DIR}/ovpn_gui.py"
chmod +x "${INSTALL_DIR}/ovpn_gui.py"

echo "🖥️  در حال نصب میانبر برنامه ..."
cp "${SCRIPT_DIR}/ovpn-gui.desktop" "${DESKTOP_FILE}"
chmod 644 "${DESKTOP_FILE}"

# Update desktop database
if command -v update-desktop-database &>/dev/null; then
    update-desktop-database /usr/share/applications/ 2>/dev/null || true
fi

echo ""
echo "╔════════════════════════════════════╗"
echo "║   ✅  نصب با موفقیت انجام شد!     ║"
echo "╚════════════════════════════════════╝"
echo ""
echo "🚀  روش‌های اجرا:"
echo "   • از منوی برنامه‌ها: 'OpenVPN Client' را جستجو کنید"
echo "   • از ترمینال:  python3 /opt/ovpn-gui/ovpn_gui.py"
echo ""
