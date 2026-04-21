"""Alert system for fatigue warnings."""
import time
import os
import threading
import smtplib
from email.mime.text import MIMEText


class AlertSystem:
    """Manages audio and email alerts for fatigue detection."""

    def __init__(self, cooldown_seconds=10, email_config=None):
        self.cooldown = cooldown_seconds
        self.last_alert_time = 0
        self.alert_count = 0
        self.email_config = email_config

    def trigger_alert(self, level="WARNING", message="Fatigue detected!"):
        """Trigger an alert if cooldown has passed."""
        now = time.time()
        if now - self.last_alert_time < self.cooldown:
            return False

        self.last_alert_time = now
        self.alert_count += 1

        print(f"\n{'='*50}")
        print(f"⚠️  ALERT [{level}]: {message}")
        print(f"Alert count: {self.alert_count}")
        print(f"{'='*50}\n")

        # Play beep sound (cross-platform)
        self._play_beep()

        # Send email in background
        if self.email_config and level == "CRITICAL":
            threading.Thread(target=self._send_email, args=(level, message), daemon=True).start()

        return True

    @staticmethod
    def _play_beep():
        """Play alert beep sound."""
        try:
            if os.name == "nt":
                import winsound
                winsound.Beep(1000, 500)
            else:
                os.system("printf '\\a'")
        except Exception:
            pass

    def _send_email(self, level, message):
        """Send email alert."""
        if not self.email_config:
            return
        try:
            msg = MIMEText(f"Alert Level: {level}\nMessage: {message}\nTime: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            msg["Subject"] = f"Driver Fatigue Alert - {level}"
            msg["From"] = self.email_config.get("from", "nikhilsiddartha21@gmail.com")
            msg["To"] = self.email_config.get("to", "baladeep.2006@gmail.com")

            with smtplib.SMTP(self.email_config.get("smtp_server", ""), self.email_config.get("smtp_port", 587)) as server:
                server.starttls()
                server.login(self.email_config["from"], self.email_config["password"])
                server.send_message(msg)
            print("[Alert] Email sent.")
        except Exception as e:
            print(f"[Alert] Email failed: {e}")


# """
# Alert System Module.
# Handles audio alerts, visual warnings, and email notifications.
# Enhanced with centralized emergency handling, cooldown protection,
# GPS-linked emails, and fail-safe error handling.
# """

# import time
# import threading
# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# import os
# import requests


# # ─── Constants ───────────────────────────────────────────────────────────────
# BEEP_LIMIT_FOR_EMAIL = 5           # Send email after this many beeps
# FATIGUE_DANGER_THRESHOLD = 0.80    # Fatigue probability threshold for email
# EMAIL_COOLDOWN = 300               # 5-minute cooldown between emails (seconds)
# GPS_SERVER_URL = "http://localhost:5000/gps"
# GPS_TIMEOUT = 3                    # seconds


# class AlertSystem:
#     """
#     Multi-modal alert system for driver fatigue warnings.
#     Includes centralized emergency handling with email cooldown,
#     GPS integration, and fail-safe operations.
#     """

#     def __init__(self, cooldown_seconds=10, email_config=None):
#         self.cooldown_seconds = cooldown_seconds      # beep cooldown
#         self.last_alert_time = 0
#         self.alert_count = 0

#         # ── Email configuration ──────────────────────────────────────────
#         # Accepts explicit config dict OR falls back to environment variables
#         if email_config:
#             self.email_config = email_config
#         else:
#             sender = os.getenv("EMAIL_SENDER")
#             password = os.getenv("EMAIL_PASSWORD")
#             recipient = os.getenv("EMAIL_RECIPIENT")
#             if sender and password and recipient:
#                 self.email_config = {
#                     "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
#                     "port": int(os.getenv("SMTP_PORT", "587")),
#                     "sender": sender,
#                     "password": password,
#                     "recipient": recipient,
#                 }
#             else:
#                 self.email_config = None

#         # ── Email cooldown state ─────────────────────────────────────────
#         self.last_email_time = None
#         self.beep_count = 0

#     # ─── Public API ──────────────────────────────────────────────────────────

#     def trigger(self, level, message="Fatigue detected!", fatigue_prob=0.0):
#         """
#         Trigger an alert if cooldown has elapsed.

#         Args:
#             level: "warning", "danger", "critical"
#             message: alert message
#             fatigue_prob: current fatigue probability (for emergency check)

#         Returns:
#             True if alert was triggered, False if suppressed by cooldown.
#         """
#         now = time.time()
#         if now - self.last_alert_time < self.cooldown_seconds:
#             return False

#         self.last_alert_time = now
#         self.alert_count += 1

#         print(f"\n{'='*50}")
#         print(f"⚠️  ALERT [{level.upper()}]: {message}")
#         print(f"{'='*50}\n")

#         # Audio alert (non-blocking) + increment beep counter
#         self._beep(level)

#         # Centralized emergency check (email if conditions met)
#         self.handle_emergency(fatigue_prob, self.beep_count)

#         return True

#     def handle_emergency(self, fatigue_score, beep_count):
#         """
#         Centralized emergency handler.
#         Checks ALL trigger conditions, applies cooldown, fetches GPS,
#         and sends email safely.

#         Trigger conditions (any one is sufficient):
#             1. beep_count >= BEEP_LIMIT_FOR_EMAIL
#             2. fatigue_score >= FATIGUE_DANGER_THRESHOLD
#         """
#         # ── Check trigger conditions ─────────────────────────────────────
#         triggered = (
#             beep_count >= BEEP_LIMIT_FOR_EMAIL
#             or fatigue_score >= FATIGUE_DANGER_THRESHOLD
#         )
#         if not triggered:
#             return

#         # ── Cooldown protection ──────────────────────────────────────────
#         now = time.time()
#         if self.last_email_time is not None:
#             elapsed = now - self.last_email_time
#             if elapsed < EMAIL_COOLDOWN:
#                 remaining = int(EMAIL_COOLDOWN - elapsed)
#                 print(f"[AlertSystem] Email cooldown active ({remaining}s remaining). Skipping.")
#                 return

#         # ── Fetch GPS (fail-safe) ────────────────────────────────────────
#         gps = self._fetch_gps()

#         # ── Send email in background thread (non-blocking) ───────────────
#         if self.email_config:
#             self.last_email_time = now
#             threading.Thread(
#                 target=self._send_emergency_email,
#                 args=(fatigue_score, beep_count, gps),
#                 daemon=True,
#             ).start()
#         else:
#             print("[AlertSystem] Email not configured. Skipping email alert.")

#     # ─── Private helpers ─────────────────────────────────────────────────────

#     def _beep(self, level):
#         """Play audio alert and increment beep counter."""
#         self.beep_count += 1
#         try:
#             if level == "critical":
#                 os.system("echo -e '\\a\\a\\a' 2>/dev/null || true")
#             else:
#                 os.system("echo -e '\\a' 2>/dev/null || true")
#         except Exception:
#             pass

#     def _fetch_gps(self):
#         """
#         Fetch GPS coordinates from Flask server.
#         Returns dict with lat, lng, maps_link or None on failure.
#         """
#         try:
#             resp = requests.get(GPS_SERVER_URL, timeout=GPS_TIMEOUT)
#             if resp.status_code == 200:
#                 data = resp.json()
#                 lat = data.get("lat")
#                 lng = data.get("lng")
#                 if lat is not None and lng is not None:
#                     return {
#                         "lat": lat,
#                         "lng": lng,
#                         "maps_link": f"https://www.google.com/maps?q={lat},{lng}",
#                     }
#         except Exception as e:
#             print(f"[AlertSystem] GPS fetch failed: {e}")
#         return None

#     def _send_emergency_email(self, fatigue_score, beep_count, gps):
#         """
#         Send a rich emergency email with fatigue data and GPS location.
#         Fail-safe: exceptions are caught and logged — system never crashes.
#         """
#         try:
#             timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

#             # ── Build location block ─────────────────────────────────────
#             if gps:
#                 location_text = (
#                     f"📍 Location:\n"
#                     f"   Latitude:  {gps['lat']}\n"
#                     f"   Longitude: {gps['lng']}\n"
#                     f"   Google Maps: {gps['maps_link']}\n"
#                 )
#             else:
#                 location_text = "📍 Location: Not available (GPS offline)\n"

#             # ── Plain-text body ──────────────────────────────────────────
#             body = (
#                 "🚨🚨🚨  DRIVER FATIGUE ALERT  🚨🚨🚨\n"
#                 "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
#                 f"⚠️  Fatigue Score : {fatigue_score:.2f}\n"
#                 f"🔔 Beep Count    : {beep_count}\n\n"
#                 f"{location_text}\n"
#                 f"🕐 Timestamp     : {timestamp}\n\n"
#                 "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
#                 "This is an automated alert from the\n"
#                 "Driver Fatigue Detection System.\n"
#                 "Please check on the driver immediately.\n"
#             )

#             msg = MIMEMultipart("alternative")
#             msg["Subject"] = "🚨 DRIVER FATIGUE ALERT — Immediate Attention Required"
#             msg["From"] = self.email_config["nikhilsiddartha21@gmail.com"]
#             msg["To"] = self.email_config["baladeep.2006@gmail.com"]
#             msg.attach(MIMEText(body, "plain"))

#             # ── HTML version (richer rendering in email clients) ─────────
#             maps_html = ""
#             if gps:
#                 maps_html = (
#                     f'<p><strong>📍 Location:</strong><br>'
#                     f'Lat: {gps["lat"]}, Lng: {gps["lng"]}<br>'
#                     f'<a href="{gps["maps_link"]}">Open in Google Maps</a></p>'
#                 )
#             else:
#                 maps_html = "<p><strong>📍 Location:</strong> Not available (GPS offline)</p>"

#             html_body = f"""
#             <div style="font-family:Arial,sans-serif;max-width:500px;margin:auto;
#                         border:2px solid #e74c3c;border-radius:10px;padding:24px;">
#                 <h2 style="color:#e74c3c;text-align:center;">
#                     🚨 DRIVER FATIGUE ALERT 🚨
#                 </h2>
#                 <hr style="border:1px solid #eee;">
#                 <table style="width:100%;font-size:15px;">
#                     <tr><td><strong>⚠️ Fatigue Score</strong></td>
#                         <td style="text-align:right;font-size:18px;color:#e74c3c;">
#                             <strong>{fatigue_score:.2f}</strong></td></tr>
#                     <tr><td><strong>🔔 Beep Count</strong></td>
#                         <td style="text-align:right;">{beep_count}</td></tr>
#                 </table>
#                 {maps_html}
#                 <p><strong>🕐 Time:</strong> {timestamp}</p>
#                 <hr style="border:1px solid #eee;">
#                 <p style="color:#888;font-size:12px;text-align:center;">
#                     Automated alert — Driver Fatigue Detection System
#                 </p>
#             </div>
#             """
#             msg.attach(MIMEText(html_body, "html"))

#             # ── Send via SMTP ────────────────────────────────────────────
#             with smtplib.SMTP(self.email_config["smtp_server"],
#                               self.email_config["port"]) as server:
#                 server.starttls()
#                 server.login(self.email_config["sender"],
#                              self.email_config["password"])
#                 server.send_message(msg)

#             print(f"[AlertSystem] ✅ Emergency email sent to {self.email_config['recipient']}")

#         except Exception as e:
#             # FAIL-SAFE: log error but never crash the system
#             print(f"[AlertSystem] ❌ Email failed: {e}")
