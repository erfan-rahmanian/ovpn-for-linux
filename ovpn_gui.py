#!/usr/bin/env python3
"""
OpenVPN GUI - A modern graphical OpenVPN client for Linux
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib, Gio, Pango

import subprocess
import os
import sys
import signal
import tempfile
import threading
import re
import shutil
import time


# ─────────────────────────────────────────────
# CSS Theme
# ─────────────────────────────────────────────
CSS = b"""
@keyframes pulse-glow {
    0%   { box-shadow: 0 0 6px alpha(@accent_color, 0.3); }
    50%  { box-shadow: 0 0 16px alpha(@accent_color, 0.6); }
    100% { box-shadow: 0 0 6px alpha(@accent_color, 0.3); }
}

window {
    background-color: #1a1b26;
    font-family: "Vazirmatn", "Vazir", "Sahel", "Tahoma", "Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;
}

headerbar {
    background: linear-gradient(135deg, #1a1b26, #24283b);
    border-bottom: 1px solid #414868;
    min-height: 42px;
    padding: 0 12px;
}

headerbar label.title {
    color: #c0caf5;
    font-weight: 700;
    font-size: 15px;
}

.main-container {
    background-color: #1a1b26;
    padding: 16px;
}

.card {
    background-color: #24283b;
    border-radius: 12px;
    border: 1px solid #414868;
    padding: 20px;
    margin-bottom: 12px;
}

.card-title {
    color: #7aa2f7;
    font-weight: 700;
    font-size: 14px;
    margin-bottom: 8px;
}

.status-bar {
    background-color: #1f2335;
    border-radius: 10px;
    border: 1px solid #414868;
    padding: 14px 20px;
    margin-bottom: 12px;
}

.status-label {
    color: #a9b1d6;
    font-size: 13px;
}

.status-disconnected {
    color: #f7768e;
    font-weight: 700;
    font-size: 13px;
}

.status-connecting {
    color: #e0af68;
    font-weight: 700;
    font-size: 13px;
}

.status-connected {
    color: #9ece6a;
    font-weight: 700;
    font-size: 13px;
}

.accent-btn {
    background: linear-gradient(135deg, #7aa2f7, #7dcfff);
    color: #1a1b26;
    border-radius: 8px;
    border: none;
    padding: 10px 28px;
    font-weight: 700;
    font-size: 13px;
    min-height: 38px;
    transition: all 200ms ease;
}

.accent-btn:hover {
    background: linear-gradient(135deg, #89b4fa, #89dcff);
}

.accent-btn:active {
    background: linear-gradient(135deg, #6a92e7, #6dbfef);
}

.danger-btn {
    background: linear-gradient(135deg, #f7768e, #ff9e64);
    color: #1a1b26;
    border-radius: 8px;
    border: none;
    padding: 10px 28px;
    font-weight: 700;
    font-size: 13px;
    min-height: 38px;
    transition: all 200ms ease;
}

.danger-btn:hover {
    background: linear-gradient(135deg, #ff8a9e, #ffb074);
}

.secondary-btn {
    background-color: #414868;
    color: #c0caf5;
    border-radius: 8px;
    border: 1px solid #565f89;
    padding: 8px 20px;
    font-weight: 600;
    font-size: 12px;
    min-height: 34px;
    transition: all 200ms ease;
}

.secondary-btn:hover {
    background-color: #565f89;
}

.config-text text {
    background-color: #1a1b26;
    color: #a9b1d6;
    font-family: "JetBrains Mono", "Fira Code", "Source Code Pro", monospace;
    font-size: 12px;
}

.config-text {
    border-radius: 8px;
    border: 1px solid #414868;
}

.log-view text {
    background-color: #13141c;
    color: #737aa2;
    font-family: "JetBrains Mono", "Fira Code", "Source Code Pro", monospace;
    font-size: 11px;
}

.log-view {
    border-radius: 8px;
    border: 1px solid #33384d;
}

notebook header {
    background-color: #1a1b26;
    border-bottom: 1px solid #414868;
}

notebook header tabs {
    background-color: transparent;
}

notebook header tab {
    background-color: transparent;
    color: #565f89;
    padding: 8px 18px;
    border: none;
    font-weight: 600;
    font-size: 12px;
    border-bottom: 2px solid transparent;
    transition: all 200ms ease;
}

notebook header tab:checked {
    color: #7aa2f7;
    border-bottom: 2px solid #7aa2f7;
    background-color: transparent;
}

notebook header tab:hover {
    color: #a9b1d6;
}

notebook > stack {
    background-color: #1a1b26;
}

.dot-indicator {
    min-width: 10px;
    min-height: 10px;
    border-radius: 5px;
    margin-right: 8px;
}

.dot-disconnected {
    background-color: #f7768e;
    box-shadow: 0 0 6px alpha(#f7768e, 0.5);
}

.dot-connecting {
    background-color: #e0af68;
    box-shadow: 0 0 6px alpha(#e0af68, 0.5);
}

.dot-connected {
    background-color: #9ece6a;
    box-shadow: 0 0 8px alpha(#9ece6a, 0.5);
}

.info-label {
    color: #565f89;
    font-size: 11px;
}

.import-drop-area {
    border: 2px dashed #414868;
    border-radius: 12px;
    padding: 24px;
    background-color: #1f2335;
    transition: all 200ms ease;
}

.import-drop-area:hover {
    border-color: #7aa2f7;
}

.import-icon {
    color: #565f89;
    font-size: 32px;
}

.import-text {
    color: #a9b1d6;
    font-size: 13px;
}

.timer-label {
    color: #7aa2f7;
    font-family: "JetBrains Mono", "Fira Code", monospace;
    font-size: 22px;
    font-weight: 700;
}

.server-label {
    color: #c0caf5;
    font-size: 13px;
}

.ip-label {
    color: #9ece6a;
    font-family: "JetBrains Mono", "Fira Code", monospace;
    font-size: 13px;
}
"""


class OpenVPNApp(Gtk.Window):
    """Main OpenVPN GUI Application Window."""

    STATE_DISCONNECTED = 0
    STATE_CONNECTING = 1
    STATE_CONNECTED = 2

    def __init__(self):
        super().__init__(title="OpenVPN Client")
        self.set_default_size(700, 700)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("network-vpn")

        # Apply CSS
        style_provider = Gtk.CssProvider()
        style_provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            style_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # State
        self.vpn_process = None
        self.config_temp_file = None
        self.auth_temp_file = None
        self.connection_state = self.STATE_DISCONNECTED
        self.connect_time = None
        self.timer_id = None
        self.monitor_thread = None
        self.should_stop_monitor = False

        # Build UI
        self._build_ui()

        # Handle window close
        self.connect("delete-event", self._on_delete)

    def _build_ui(self):
        """Build the complete UI."""
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(main_box)

        # ── Header Bar ──
        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        title_label = Gtk.Label(label="⛡  OpenVPN Client")
        title_label.get_style_context().add_class("title")
        header.set_custom_title(title_label)
        self.set_titlebar(header)

        # ── Scrollable content ──
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        main_box.pack_start(scroll, True, True, 0)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        content.get_style_context().add_class("main-container")
        scroll.add(content)

        # ── Status Bar ──
        status_frame = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        status_frame.get_style_context().add_class("status-bar")
        content.pack_start(status_frame, False, True, 0)

        # Status dot
        self.status_dot = Gtk.DrawingArea()
        self.status_dot.set_size_request(10, 10)
        self.status_dot.get_style_context().add_class("dot-indicator")
        self.status_dot.get_style_context().add_class("dot-disconnected")
        status_frame.pack_start(self.status_dot, False, False, 0)

        status_text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        status_frame.pack_start(status_text_box, True, True, 0)

        self.status_label = Gtk.Label(label="قطع شده", xalign=0)
        self.status_label.get_style_context().add_class("status-disconnected")
        status_text_box.pack_start(self.status_label, False, True, 0)

        self.status_detail = Gtk.Label(label="هیچ کانفیگی فعال نیست", xalign=0)
        self.status_detail.get_style_context().add_class("info-label")
        status_text_box.pack_start(self.status_detail, False, True, 0)

        # Timer & IP on the right
        right_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        right_box.set_halign(Gtk.Align.END)
        right_box.set_valign(Gtk.Align.CENTER)
        status_frame.pack_end(right_box, False, False, 0)

        self.timer_label = Gtk.Label(label="00:00:00")
        self.timer_label.get_style_context().add_class("timer-label")
        right_box.pack_start(self.timer_label, False, True, 0)

        self.server_info_label = Gtk.Label(label="")
        self.server_info_label.get_style_context().add_class("info-label")
        self.server_info_label.set_halign(Gtk.Align.END)
        right_box.pack_start(self.server_info_label, False, True, 0)

        # ── Notebook (tabs) ──
        self.notebook = Gtk.Notebook()
        self.notebook.set_tab_pos(Gtk.PositionType.TOP)
        content.pack_start(self.notebook, True, True, 0)

        # ===== Tab 1: Config Import =====
        config_page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        config_page.set_margin_top(16)
        config_page.set_margin_start(4)
        config_page.set_margin_end(4)

        # Import file section
        import_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        import_card.get_style_context().add_class("card")
        config_page.pack_start(import_card, False, True, 0)

        card_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        import_card.pack_start(card_header, False, True, 0)

        import_title = Gtk.Label(label="📂  ایمپورت فایل کانفیگ", xalign=0)
        import_title.get_style_context().add_class("card-title")
        card_header.pack_start(import_title, True, True, 0)

        self.import_btn = Gtk.Button(label="انتخاب فایل …")
        self.import_btn.get_style_context().add_class("secondary-btn")
        self.import_btn.connect("clicked", self._on_import_file)
        card_header.pack_end(self.import_btn, False, False, 0)

        self.file_label = Gtk.Label(label="هیچ فایلی انتخاب نشده", xalign=0)
        self.file_label.get_style_context().add_class("info-label")
        self.file_label.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
        import_card.pack_start(self.file_label, False, True, 0)

        # Paste config section
        paste_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        paste_card.get_style_context().add_class("card")
        config_page.pack_start(paste_card, True, True, 0)

        paste_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        paste_card.pack_start(paste_header, False, True, 0)

        paste_title = Gtk.Label(label="📋  پیست کانفیگ", xalign=0)
        paste_title.get_style_context().add_class("card-title")
        paste_header.pack_start(paste_title, True, True, 0)

        clear_btn = Gtk.Button(label="پاک کردن")
        clear_btn.get_style_context().add_class("secondary-btn")
        clear_btn.connect("clicked", self._on_clear_config)
        paste_header.pack_end(clear_btn, False, False, 0)

        config_scroll = Gtk.ScrolledWindow()
        config_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        config_scroll.set_min_content_height(200)
        config_scroll.get_style_context().add_class("config-text")
        paste_card.pack_start(config_scroll, True, True, 0)

        self.config_textview = Gtk.TextView()
        self.config_textview.set_monospace(True)
        self.config_textview.set_wrap_mode(Gtk.WrapMode.CHAR)
        self.config_textview.set_left_margin(12)
        self.config_textview.set_right_margin(12)
        self.config_textview.set_top_margin(8)
        self.config_textview.set_bottom_margin(8)
        config_scroll.add(self.config_textview)

        self.config_buffer = self.config_textview.get_buffer()

        info = Gtk.Label(
            label="کانفیگ .ovpn خود را اینجا بچسبانید — نیازی به جدا کردن سرتیفیکیت‌ یا رمز نیست",
            xalign=0
        )
        info.get_style_context().add_class("info-label")
        paste_card.pack_start(info, False, True, 0)

        # Connect button area
        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        btn_box.set_halign(Gtk.Align.END)
        btn_box.set_margin_top(4)
        config_page.pack_start(btn_box, False, True, 0)

        self.connect_btn = Gtk.Button(label="⚡  اتصال")
        self.connect_btn.get_style_context().add_class("accent-btn")
        self.connect_btn.connect("clicked", self._on_connect)
        btn_box.pack_end(self.connect_btn, False, False, 0)

        self.disconnect_btn = Gtk.Button(label="✕  قطع اتصال")
        self.disconnect_btn.get_style_context().add_class("danger-btn")
        self.disconnect_btn.connect("clicked", self._on_disconnect)
        self.disconnect_btn.set_sensitive(False)
        btn_box.pack_end(self.disconnect_btn, False, False, 0)

        self.notebook.append_page(config_page, Gtk.Label(label="  کانفیگ  "))

        # ===== Tab 2: Logs =====
        log_page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        log_page.set_margin_top(16)
        log_page.set_margin_start(4)
        log_page.set_margin_end(4)

        log_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        log_card.get_style_context().add_class("card")
        log_page.pack_start(log_card, True, True, 0)

        log_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        log_card.pack_start(log_header, False, True, 0)

        log_title = Gtk.Label(label="📃  لاگ‌های اتصال", xalign=0)
        log_title.get_style_context().add_class("card-title")
        log_header.pack_start(log_title, True, True, 0)

        clear_log_btn = Gtk.Button(label="پاک کردن لاگ")
        clear_log_btn.get_style_context().add_class("secondary-btn")
        clear_log_btn.connect("clicked", self._on_clear_log)
        log_header.pack_end(clear_log_btn, False, False, 0)

        log_scroll = Gtk.ScrolledWindow()
        log_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        log_scroll.set_min_content_height(350)
        log_scroll.get_style_context().add_class("log-view")
        log_card.pack_start(log_scroll, True, True, 0)

        self.log_textview = Gtk.TextView()
        self.log_textview.set_monospace(True)
        self.log_textview.set_editable(False)
        self.log_textview.set_cursor_visible(False)
        self.log_textview.set_wrap_mode(Gtk.WrapMode.CHAR)
        self.log_textview.set_left_margin(12)
        self.log_textview.set_right_margin(12)
        self.log_textview.set_top_margin(8)
        self.log_textview.set_bottom_margin(8)
        log_scroll.add(self.log_textview)

        self.log_buffer = self.log_textview.get_buffer()

        self.notebook.append_page(log_page, Gtk.Label(label="  لاگ‌ها  "))

    # ─────────────────────────────────────────────
    # Config Import
    # ─────────────────────────────────────────────
    def _on_import_file(self, button):
        """Open a file chooser to import a .ovpn config file."""
        dialog = Gtk.FileChooserDialog(
            title="انتخاب فایل کانفیگ OpenVPN",
            parent=self,
            action=Gtk.FileChooserAction.OPEN,
        )
        dialog.add_buttons(
            "لغو", Gtk.ResponseType.CANCEL,
            "باز کردن", Gtk.ResponseType.OK
        )

        # Filters
        ovpn_filter = Gtk.FileFilter()
        ovpn_filter.set_name("فایل‌های OpenVPN (*.ovpn, *.conf)")
        ovpn_filter.add_pattern("*.ovpn")
        ovpn_filter.add_pattern("*.conf")
        dialog.add_filter(ovpn_filter)

        all_filter = Gtk.FileFilter()
        all_filter.set_name("همه فایل‌ها")
        all_filter.add_pattern("*")
        dialog.add_filter(all_filter)

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filepath = dialog.get_filename()
            try:
                with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
                self.config_buffer.set_text(content)
                self.file_label.set_text(f"✓  {os.path.basename(filepath)}")
                self._append_log(f"[INFO] فایل لود شد: {filepath}")
            except Exception as e:
                self._show_error(f"خطا در خواندن فایل:\n{e}")
        dialog.destroy()

    def _on_clear_config(self, button):
        """Clear the config text view."""
        self.config_buffer.set_text("")
        self.file_label.set_text("هیچ فایلی انتخاب نشده")

    def _on_clear_log(self, button):
        """Clear the log text view."""
        self.log_buffer.set_text("")

    # ─────────────────────────────────────────────
    # Config Processing
    # ─────────────────────────────────────────────
    def _process_config(self, raw_config):
        """
        Process the raw config text to fix common issues and handle credentials.
        - If <auth-user-pass> block is inline, extract credentials to a temp file.
        - If <cert> exists but <key> is missing, remove the <cert> block to avoid errors.
        - Add 'data-ciphers AES-256-CBC' if deprecated cipher option is used without data-ciphers.
        - Write the final config to a temp file.
        Returns the path to the temp config file, or None on error.
        """
        self._cleanup_temp_files()

        config_text = raw_config

        # ─────────────────────────────────────────────
        # 1. Handle Missing Private Key (Auto-Fix)
        # ─────────────────────────────────────────────
        has_cert = '<cert>' in config_text
        has_key = '<key>' in config_text
        
        # Check if key is referenced via file directive
        key_file_directive = re.search(r'^\s*key\s+\S+', config_text, re.MULTILINE)
        
        if has_cert and not has_key and not key_file_directive:
            self._append_log("[WARNING] سرتیفیکیت در کانفیگ موجود است اما کلید خصوصی (Private Key) یافت نشد.")
            self._append_log("[INFO] تلاش برای حذف سرتیفیکیت جهت اتصال با نام کاربری/رمز عبور ...")
            
            # Remove <cert>...</cert> block
            config_text = re.sub(
                r'<cert>.*?</cert>',
                '',
                config_text,
                flags=re.DOTALL
            )
            # Remove 'cert' directive if present
            config_text = re.sub(r'^\s*cert\s+.*$', '', config_text, flags=re.MULTILINE)

        # ─────────────────────────────────────────────
        # 2. Fix Deprecated Cipher (Auto-Fix)
        # ─────────────────────────────────────────────
        # If 'cipher AES-256-CBC' is present but 'data-ciphers' is missing
        if 'cipher AES-256-CBC' in config_text and 'data-ciphers' not in config_text:
            self._append_log("[INFO] افزودن پشتیبانی از رمزنگاری AES-256-CBC ...")
            config_text += "\ndata-ciphers AES-256-GCM:AES-128-GCM:CHACHA20-POLY1305:AES-256-CBC\n"

        # ─────────────────────────────────────────────
        # 4. Enforce MSS (Crucial for unstable connections)
        # ─────────────────────────────────────────────
        # Many configs disable mssfix (0) which causes packet loss on restricted networks.
        # We forcefully set it to a safe value (1300).
        if 'mssfix' in config_text:
            self._append_log("[INFO] اصلاح تنظیمات MTU: تغییر mssfix به 1300 ...")
            config_text = re.sub(r'^\s*mssfix\s+\d+', 'mssfix 1300', config_text, flags=re.MULTILINE)
        else:
            self._append_log("[INFO] اعمال تنظیمات MTU: افزودن mssfix 1300 ...")
            config_text += "\nmssfix 1300\n"
            
        # Also ensure tun-mtu is reasonable if set to 1500 strictly
        if 'tun-mtu 1500' in config_text:
             # Just appending the lower mssfix is usually enough, but let's be safe
             pass

        # Check for inline <auth-user-pass> block
        auth_match = re.search(
            r'<auth-user-pass>\s*\n(.*?)\n</auth-user-pass>',
            config_text, re.DOTALL
        )

        if auth_match:
            creds = auth_match.group(1).strip()
            lines = creds.splitlines()
            if len(lines) >= 2:
                username = lines[0].strip()
                password = lines[1].strip()

                # Write credentials to a temp file
                self.auth_temp_file = tempfile.NamedTemporaryFile(
                    mode='w', suffix='.auth', prefix='ovpn_auth_',
                    delete=False, dir='/tmp'
                )
                self.auth_temp_file.write(f"{username}\n{password}\n")
                self.auth_temp_file.close()
                os.chmod(self.auth_temp_file.name, 0o600)

                # Remove the <auth-user-pass> block and add directive pointing to file
                config_text = re.sub(
                    r'<auth-user-pass>.*?</auth-user-pass>',
                    f'auth-user-pass {self.auth_temp_file.name}',
                    config_text, flags=re.DOTALL
                )
                self._append_log("[INFO] اطلاعات ورود از کانفیگ استخراج شد")
        else:
            # Check if there's a standalone auth-user-pass directive (without inline block)
            # If it exists and points to a file, leave it as is
            pass

        # Write the config to a temp file
        self.config_temp_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.ovpn', prefix='ovpn_config_',
            delete=False, dir='/tmp'
        )
        self.config_temp_file.write(config_text)
        self.config_temp_file.close()
        os.chmod(self.config_temp_file.name, 0o600)

        return self.config_temp_file.name

    # ─────────────────────────────────────────────
    # Connection Management
    # ─────────────────────────────────────────────
    def _on_connect(self, button):
        """Connect to VPN using the provided config."""
        start, end = self.config_buffer.get_bounds()
        config_text = self.config_buffer.get_text(start, end, True).strip()

        if not config_text:
            self._show_error("لطفاً ابتدا کانفیگ را وارد کنید یا فایل را ایمپورت کنید.")
            return

        # Basic validation
        if 'remote' not in config_text.lower():
            self._show_error("کانفیگ نامعتبر به نظر می‌رسد — دستور 'remote' یافت نشد.")
            return

        config_path = self._process_config(config_text)
        if not config_path:
            return

        # Extract server info for display
        server_match = re.search(r'remote\s+(\S+)\s+(\d+)', config_text)
        if server_match:
            server = server_match.group(1)
            port = server_match.group(2)
            self.server_info_label.set_text(f"{server}:{port}")
        
        self._set_state(self.STATE_CONNECTING)
        self._append_log("[INFO] در حال اتصال به سرور OpenVPN ...")
        self._append_log(f"[INFO] فایل کانفیگ: {config_path}")

        # Switch to log tab
        self.notebook.set_current_page(1)

        # Start openvpn via pkexec in a thread
        self.should_stop_monitor = False
        self.monitor_thread = threading.Thread(target=self._run_openvpn, args=(config_path,), daemon=True)
        self.monitor_thread.start()

    def _run_openvpn(self, config_path):
        """Run openvpn in a subprocess (called from a thread)."""
        try:
            cmd = ['pkexec', 'openvpn', '--config', config_path]
            self.vpn_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )

            for line in iter(self.vpn_process.stdout.readline, ''):
                if self.should_stop_monitor:
                    break
                line = line.rstrip('\n')
                if line:
                    GLib.idle_add(self._append_log, line)

                    # Detect successful connection
                    if 'Initialization Sequence Completed' in line:
                        GLib.idle_add(self._set_state, self.STATE_CONNECTED)

                    # Detect errors
                    if 'AUTH_FAILED' in line:
                        GLib.idle_add(self._append_log, "[ERROR] احراز هویت ناموفق بود!")

                    if 'Connection refused' in line or 'SIGTERM' in line:
                        GLib.idle_add(self._handle_disconnect)

            # Process exited
            ret = self.vpn_process.wait()
            GLib.idle_add(self._append_log, f"[INFO] پروسه OpenVPN خاتمه یافت (کد: {ret})")
            GLib.idle_add(self._handle_disconnect)

        except FileNotFoundError:
            GLib.idle_add(self._append_log, "[ERROR] openvpn یا pkexec یافت نشد!")
            GLib.idle_add(self._handle_disconnect)
        except Exception as e:
            GLib.idle_add(self._append_log, f"[ERROR] {str(e)}")
            GLib.idle_add(self._handle_disconnect)

    def _on_disconnect(self, button):
        """Disconnect from VPN."""
        self._append_log("[INFO] در حال قطع اتصال ...")
        self.should_stop_monitor = True
        if self.vpn_process and self.vpn_process.poll() is None:
            try:
                # Send SIGTERM to the openvpn process (running as root via pkexec)
                subprocess.run(['pkexec', 'kill', str(self.vpn_process.pid)], timeout=5)
            except Exception:
                try:
                    subprocess.run(['pkexec', 'kill', '-9', str(self.vpn_process.pid)], timeout=5)
                except Exception:
                    pass
        self._handle_disconnect()

    def _handle_disconnect(self):
        """Handle disconnect state."""
        if self.connection_state == self.STATE_DISCONNECTED:
            return
        self._set_state(self.STATE_DISCONNECTED)
        self._cleanup_temp_files()
        self._append_log("[INFO] اتصال قطع شد")

    # ─────────────────────────────────────────────
    # State Management
    # ─────────────────────────────────────────────
    def _set_state(self, state):
        """Update connection state and UI."""
        self.connection_state = state

        # Remove old dot classes
        for cls in ["dot-disconnected", "dot-connecting", "dot-connected"]:
            self.status_dot.get_style_context().remove_class(cls)

        # Remove old status classes
        for cls in ["status-disconnected", "status-connecting", "status-connected"]:
            self.status_label.get_style_context().remove_class(cls)

        if state == self.STATE_DISCONNECTED:
            self.status_dot.get_style_context().add_class("dot-disconnected")
            self.status_label.set_text("قطع شده")
            self.status_label.get_style_context().add_class("status-disconnected")
            self.status_detail.set_text("هیچ کانفیگی فعال نیست")
            self.connect_btn.set_sensitive(True)
            self.disconnect_btn.set_sensitive(False)
            self.config_textview.set_editable(True)
            self.import_btn.set_sensitive(True)
            self.server_info_label.set_text("")
            self._stop_timer()
            self.timer_label.set_text("00:00:00")

        elif state == self.STATE_CONNECTING:
            self.status_dot.get_style_context().add_class("dot-connecting")
            self.status_label.set_text("در حال اتصال …")
            self.status_label.get_style_context().add_class("status-connecting")
            self.status_detail.set_text("در حال برقراری تونل")
            self.connect_btn.set_sensitive(False)
            self.disconnect_btn.set_sensitive(True)
            self.config_textview.set_editable(False)
            self.import_btn.set_sensitive(False)

        elif state == self.STATE_CONNECTED:
            self.status_dot.get_style_context().add_class("dot-connected")
            self.status_label.set_text("متصل ✓")
            self.status_label.get_style_context().add_class("status-connected")
            self.status_detail.set_text("تمام ترافیک سیستم از طریق VPN")
            self.connect_btn.set_sensitive(False)
            self.disconnect_btn.set_sensitive(True)
            self.connect_time = time.time()
            self._start_timer()

    # ─────────────────────────────────────────────
    # Timer
    # ─────────────────────────────────────────────
    def _start_timer(self):
        """Start the connection timer."""
        self._stop_timer()
        self.timer_id = GLib.timeout_add(1000, self._update_timer)

    def _stop_timer(self):
        """Stop the connection timer."""
        if self.timer_id:
            GLib.source_remove(self.timer_id)
            self.timer_id = None

    def _update_timer(self):
        """Update the timer display."""
        if self.connection_state != self.STATE_CONNECTED or self.connect_time is None:
            return False
        elapsed = int(time.time() - self.connect_time)
        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60
        self.timer_label.set_text(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        return True

    # ─────────────────────────────────────────────
    # Logging
    # ─────────────────────────────────────────────
    def _append_log(self, text):
        """Append a line to the log view."""
        timestamp = time.strftime("%H:%M:%S")
        end_iter = self.log_buffer.get_end_iter()
        self.log_buffer.insert(end_iter, f"[{timestamp}] {text}\n")
        # Auto-scroll to bottom
        mark = self.log_buffer.create_mark(None, self.log_buffer.get_end_iter(), False)
        self.log_textview.scroll_to_mark(mark, 0, False, 0, 0)

    # ─────────────────────────────────────────────
    # Utilities
    # ─────────────────────────────────────────────
    def _show_error(self, message):
        """Show an error dialog."""
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="خطا",
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()

    def _cleanup_temp_files(self):
        """Remove temporary config and auth files."""
        for attr in ['config_temp_file', 'auth_temp_file']:
            tmp = getattr(self, attr, None)
            if tmp and hasattr(tmp, 'name') and os.path.exists(tmp.name):
                try:
                    os.unlink(tmp.name)
                except Exception:
                    pass
            setattr(self, attr, None)

    def _on_delete(self, widget, event):
        """Handle window close — disconnect first if connected."""
        if self.connection_state != self.STATE_DISCONNECTED:
            dialog = Gtk.MessageDialog(
                transient_for=self,
                flags=0,
                message_type=Gtk.MessageType.QUESTION,
                buttons=Gtk.ButtonsType.YES_NO,
                text="اتصال VPN فعال است",
            )
            dialog.format_secondary_text("آیا می‌خواهید VPN را قطع کرده و خارج شوید؟")
            response = dialog.run()
            dialog.destroy()
            if response != Gtk.ResponseType.YES:
                return True  # Cancel close

            self._on_disconnect(None)
            # Give it a moment to clean up
            GLib.timeout_add(500, Gtk.main_quit)
            return True

        self._cleanup_temp_files()
        Gtk.main_quit()
        return False


def main():
    app = OpenVPNApp()
    app.show_all()
    
    # Handle Ctrl+C from terminal
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    
    Gtk.main()


if __name__ == "__main__":
    main()
