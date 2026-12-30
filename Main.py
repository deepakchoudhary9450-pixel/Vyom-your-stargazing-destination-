import datetime
import json
import math
import os
import ephem

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.camera import Camera
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform

try:
    from plyer import compass, gps, accelerometer
except Exception:
    compass = None
    gps = None
    accelerometer = None

try:
    if platform == "android":
        from android.permissions import Permission, request_permissions
except Exception:
    Permission = None
    request_permissions = None


SOLAR_BODIES = {
    "sun": ephem.Sun,
    "moon": ephem.Moon,
    "mercury": ephem.Mercury,
    "venus": ephem.Venus,
    "mars": ephem.Mars,
    "jupiter": ephem.Jupiter,
    "saturn": ephem.Saturn,
    "uranus": ephem.Uranus,
    "neptune": ephem.Neptune,
}

BRIGHT_STARS = [
    ("Sirius", "Canis Major", "06:45:08.9", "-16:42:58", -1.46, "Brightest star in Earth's night sky."),
    ("Canopus", "Carina", "06:23:57.1", "-52:41:44", -0.74, "Second-brightest star, prominent in southern skies."),
    ("Rigil Kentaurus", "Centaurus", "14:39:36.5", "-60:50:02", -0.27, "Closest star system to our Solar System (Alpha Centauri)."),
    ("Arcturus", "Bootes", "14:15:39.7", "+19:10:56", -0.05, "Bright orange giant star in the northern hemisphere."),
    ("Vega", "Lyra", "18:36:56.3", "+38:47:01", 0.03, "Part of the Summer Triangle and former North Pole star."),
    ("Capella", "Auriga", "05:16:41.4", "+45:59:53", 0.08, "Bright yellow-white multiple star system high in winter skies."),
    ("Rigel", "Orion", "05:14:32.3", "-08:12:06", 0.13, "Blue supergiant marking the left foot of Orion."),
    ("Procyon", "Canis Minor", "07:39:18.1", "+05:13:30", 0.34, "Bright white star forming the Winter Triangle with Sirius and Betelgeuse."),
    ("Betelgeuse", "Orion", "05:55:10.3", "+07:24:25", 0.42, "Red supergiant marking Orion's right shoulder."),
    ("Altair", "Aquila", "19:50:47.0", "+08:52:06", 0.76, "Fast-spinning white star in the Summer Triangle."),
    ("Aldebaran", "Taurus", "04:35:55.2", "+16:30:33", 0.85, "Orange giant representing the fiery eye of Taurus the Bull."),
    ("Antares", "Scorpius", "16:29:24.5", "-26:25:55", 1.06, "Red supergiant heart of Scorpius, rivaling Mars in color."),
    ("Spica", "Virgo", "13:25:11.6", "-11:09:41", 0.97, "Blue-white binary star system and brightest object in Virgo."),
    ("Pollux", "Gemini", "07:45:18.9", "+28:01:34", 1.14, "Orange giant twin star in Gemini."),
    ("Fomalhaut", "Piscis Austrinus", "22:57:39.0", "-29:37:20", 1.16, "Bright autumn star surrounded by a dusty debris ring."),
    ("Deneb", "Cygnus", "20:41:25.9", "+45:16:49", 1.25, "Luminous blue-white supergiant at the tail of Cygnus."),
    ("Regulus", "Leo", "10:08:22.3", "+11:58:02", 1.36, "Heart of Leo the Lion, sitting nearly on the ecliptic."),
    ("Polaris", "Ursa Minor", "02:31:49.1", "+89:15:51", 1.98, "The North Star, marking true celestial north."),
]

SPACE_KNOWLEDGE = {
    "vyom": "Vyom is Sanskrit for outer space and the cosmos, the limitless sky beyond Earth's atmosphere.",
    "black hole": "A black hole is a region of spacetime where gravity is so strong that nothing, not even light, can escape past its event horizon.",
    "milky way": "The Milky Way is our home barred spiral galaxy, spanning roughly 100,000 light-years and holding 100-400 billion stars.",
    "andromeda": "The Andromeda Galaxy (M31) is the nearest major spiral galaxy to the Milky Way, located about 2.5 million light-years away.",
    "iss": "The International Space Station (ISS) orbits Earth every 90 minutes at about 400 km altitude and looks like a bright, steady moving star after sunset or before sunrise.",
    "orion": "Orion is one of the brightest winter constellations, recognizable by the three-star Orion's Belt (Alnitak, Alnilam, Mintaka), Betelgeuse, and Rigel.",
    "ursa major": "Ursa Major (Saptarishi in Indian astronomy) contains the seven-star Big Dipper asterism used to locate Polaris.",
    "polar": "Polaris (Dhruva Tara) sits almost directly above Earth's North Pole, remaining nearly stationary while other stars appear to circle it.",
    "eclipse": "A solar eclipse occurs when the Moon passes between Earth and the Sun; a lunar eclipse occurs when Earth casts its shadow on the Moon.",
    "meteor": "Meteors (shooting stars) are tiny space rocks burning up in Earth's atmosphere at 11 to 72 km/s.",
    "light year": "One light-year is the distance light travels in one year, about 9.46 trillion kilometers.",
}


def make_star(ra, dec):
    star = ephem.FixedBody()
    star._ra = ephem.hours(ra)
    star._dec = ephem.degrees(dec)
    star._epoch = ephem.J2000
    return star


class RoundIconButton(Button):
    def __init__(self, bg_rgba=(0.08, 0.45, 0.95, 0.92), border_rgba=(1, 1, 1, 0.35), **kwargs):
        # DejaVuSans comes with Kivy and can draw the icon symbols
        kwargs.setdefault("font_name", "DejaVuSans")
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.bg_rgba = bg_rgba
        self.border_rgba = border_rgba
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_rgba)
            Ellipse(pos=self.pos, size=self.size)
            Color(*self.border_rgba)
            Line(ellipse=(self.x, self.y, self.width, self.height), width=dp(1.4))


class SearchButton(RoundIconButton):
    """Draws the magnifying glass itself, so it works on every phone."""

    def _redraw(self, *args):
        super()._redraw()
        self.canvas.after.clear()
        with self.canvas.after:
            Color(1, 1, 1, 1)
            cx, cy = self.center_x - dp(3), self.center_y + dp(3)
            Line(circle=(cx, cy, dp(9)), width=dp(1.8))
            Line(points=[cx + dp(6.5), cy - dp(6.5), cx + dp(14), cy - dp(14)], width=dp(2.2))


class SkyReticle(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *args):
        self.canvas.clear()
        cx, cy = self.center_x, self.center_y
        r_outer = dp(82)
        r_inner = dp(26)
        with self.canvas:
            Color(0.22, 0.68, 1.0, 0.85)
            Line(circle=(cx, cy, r_outer), width=dp(1.6))
            Color(0.45, 0.85, 1.0, 0.65)
            Line(circle=(cx, cy, r_inner), width=dp(1.2))
            Line(points=[cx - r_outer - dp(12), cy, cx - r_inner, cy], width=dp(1.3))
            Line(points=[cx + r_inner, cy, cx + r_outer + dp(12), cy], width=dp(1.3))
            Line(points=[cx, cy - r_outer - dp(12), cx, cy - r_inner], width=dp(1.3))
            Line(points=[cx, cy + r_inner, cx, cy + r_outer + dp(12)], width=dp(1.3))


class VyomApp(App):
    def build(self):
        self.title = "THSF Vyom"
        Window.clearcolor = (0.02, 0.03, 0.07, 1)

        # Default coordinates (New Delhi), updated by GPS
        self.lat = 28.5100
        self.lon = 77.2050
        self.elevation = 216.0
        self.gps_active = False

        self.azimuth = 180.0
        self.altitude = 45.0
        self.camera_index = 0
        self.camera_widget = None
        self.last_answer_title = ""
        self.last_answer_body = ""
        self.notes_file = os.path.join(self.user_data_dir, "vyom_saved_notes.json")

        self.root_layout = FloatLayout()

        # Sky target reticle (the camera is added behind it after permission)
        self.reticle = SkyReticle(size_hint=(1, 1))
        self.root_layout.add_widget(self.reticle)

        # Top bar
        top_bar = BoxLayout(
            orientation="horizontal",
            size_hint=(1, None),
            height=dp(64),
            pos_hint={"top": 0.985, "x": 0},
            padding=[dp(12), dp(6), dp(12), dp(6)],
            spacing=dp(10),
        )

        self.search_btn = SearchButton(
            size_hint=(None, None),
            size=(dp(50), dp(50)),
            bg_rgba=(0.06, 0.12, 0.24, 0.92),
            border_rgba=(0.3, 0.72, 1.0, 0.8),
        )
        self.search_btn.bind(on_release=self.open_search_modal)
        top_bar.add_widget(self.search_btn)

        self.telemetry_label = Label(
            text=self._format_telemetry(),
            halign="center",
            valign="middle",
            color=(0.88, 0.95, 1.0, 1),
            font_size=dp(13),
        )
        self.telemetry_label.bind(size=self.telemetry_label.setter("text_size"))
        top_bar.add_widget(self.telemetry_label)

        self.saved_list_btn = RoundIconButton(
            text="★",
            font_size=dp(21),
            size_hint=(None, None),
            size=(dp(50), dp(50)),
            bg_rgba=(0.06, 0.12, 0.24, 0.92),
            border_rgba=(0.3, 0.72, 1.0, 0.8),
        )
        self.saved_list_btn.bind(on_release=self.open_saved_notes_modal)
        top_bar.add_widget(self.saved_list_btn)

        self.root_layout.add_widget(top_bar)

        # Answer card
        self.answer_card = BoxLayout(
            orientation="vertical",
            size_hint=(0.92, None),
            height=dp(230),
            pos_hint={"center_x": 0.5, "y": 0.17},
            padding=dp(14),
            spacing=dp(8),
        )
        self.answer_card.opacity = 0
        self.answer_card.disabled = True
        self.answer_card.bind(pos=self._draw_card_bg, size=self._draw_card_bg)

        header_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(32))
        self.card_title = Label(
            text="Sky Scan Result",
            bold=True,
            font_size=dp(16),
            color=(0.45, 0.85, 1.0, 1),
            halign="left",
            valign="middle",
        )
        self.card_title.bind(size=self.card_title.setter("text_size"))
        header_row.add_widget(self.card_title)

        self.save_note_btn = Button(
            text="Save Note",
            font_name="DejaVuSans",
            size_hint=(None, None),
            size=(dp(92), dp(30)),
            background_normal="",
            background_color=(0.12, 0.55, 0.95, 1),
            color=(1, 1, 1, 1),
            font_size=dp(12),
        )
        self.save_note_btn.bind(on_release=self.save_current_answer)
        header_row.add_widget(self.save_note_btn)

        close_card_btn = Button(
            text="✕",
            font_name="DejaVuSans",
            size_hint=(None, None),
            size=(dp(32), dp(30)),
            background_normal="",
            background_color=(0.2, 0.25, 0.35, 0.9),
            color=(1, 1, 1, 1),
            font_size=dp(14),
        )
        close_card_btn.bind(on_release=self.hide_answer_card)
        header_row.add_widget(close_card_btn)
        self.answer_card.add_widget(header_row)

        scroll = ScrollView(size_hint=(1, 1))
        self.card_body = self._wrapping_label("", dp(14))
        scroll.add_widget(self.card_body)
        self.answer_card.add_widget(scroll)

        self.root_layout.add_widget(self.answer_card)

        # Bottom dock
        bottom_dock = BoxLayout(
            orientation="horizontal",
            size_hint=(1, None),
            height=dp(92),
            pos_hint={"y": 0.02, "x": 0},
            padding=[dp(24), dp(8), dp(24), dp(8)],
            spacing=dp(24),
        )

        self.rotate_cam_btn = RoundIconButton(
            text="↻",
            font_size=dp(26),
            size_hint=(None, None),
            size=(dp(58), dp(58)),
            pos_hint={"center_y": 0.5},
            bg_rgba=(0.08, 0.16, 0.30, 0.92),
            border_rgba=(0.4, 0.78, 1.0, 0.75),
        )
        self.rotate_cam_btn.bind(on_release=self.toggle_camera_rotation)
        bottom_dock.add_widget(self.rotate_cam_btn)

        center_holder = FloatLayout(size_hint=(1, 1))
        self.scan_btn = RoundIconButton(
            text="◉",
            font_size=dp(32),
            size_hint=(None, None),
            size=(dp(74), dp(74)),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            bg_rgba=(0.05, 0.48, 0.98, 0.96),
            border_rgba=(0.75, 0.92, 1.0, 0.95),
        )
        self.scan_btn.bind(on_release=self.scan_pointed_sky)
        center_holder.add_widget(self.scan_btn)
        bottom_dock.add_widget(center_holder)

        self.send_sky_btn = RoundIconButton(
            text="➤",
            font_size=dp(24),
            size_hint=(None, None),
            size=(dp(58), dp(58)),
            pos_hint={"center_y": 0.5},
            bg_rgba=(0.05, 0.48, 0.98, 0.96),
            border_rgba=(0.75, 0.92, 1.0, 0.95),
        )
        self.send_sky_btn.bind(on_release=self.ask_about_pointed_sky)
        bottom_dock.add_widget(self.send_sky_btn)

        self.root_layout.add_widget(bottom_dock)

        Clock.schedule_once(self._start_permissions_and_sensors, 0.6)
        Clock.schedule_interval(self._update_sensors, 0.35)

        return self.root_layout

    def _wrapping_label(self, text, font_size):
        label = Label(
            text=text,
            font_size=font_size,
            color=(0.94, 0.97, 1.0, 1),
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        label.bind(
            width=lambda obj, w: setattr(obj, "text_size", (w, None)),
            texture_size=lambda obj, ts: setattr(obj, "height", ts[1]),
        )
        return label

    def _draw_card_bg(self, instance, *args):
        instance.canvas.before.clear()
        with instance.canvas.before:
            Color(0.04, 0.08, 0.17, 0.94)
            RoundedRectangle(pos=instance.pos, size=instance.size, radius=[dp(16)])
            Color(0.25, 0.68, 1.0, 0.85)
            Line(rounded_rectangle=(instance.x, instance.y, instance.width, instance.height, dp(16)), width=dp(1.4))

    def _init_camera(self):
        try:
            self.camera_widget = Camera(
                index=self.camera_index,
                resolution=(640, 480),
                play=True,
                allow_stretch=True,
                keep_ratio=False,
                size_hint=(1, 1),
            )
            # A high index puts the camera behind the buttons
            self.root_layout.add_widget(self.camera_widget, index=len(self.root_layout.children))
        except Exception:
            fallback = Label(
                text="THSF VYOM • OFFLINE SKY VIEW\n(Point device toward the sky and tap Scan)",
                color=(0.35, 0.62, 0.9, 0.55),
                halign="center",
            )
            self.root_layout.add_widget(fallback, index=len(self.root_layout.children))

    def toggle_camera_rotation(self, *args):
        if self.camera_widget is not None:
            try:
                new_index = 1 if self.camera_index == 0 else 0
                self.root_layout.remove_widget(self.camera_widget)
                self.camera_widget.play = False
                self.camera_index = new_index
                self._init_camera()
            except Exception:
                pass
        else:
            # For testing on a computer without sensors
            self.altitude = (self.altitude + 15.0) % 90.0
            self.telemetry_label.text = self._format_telemetry()

    def _start_permissions_and_sensors(self, *args):
        if platform == "android" and request_permissions and Permission:
            try:
                request_permissions(
                    [
                        Permission.CAMERA,
                        Permission.ACCESS_FINE_LOCATION,
                        Permission.ACCESS_COARSE_LOCATION,
                    ],
                    self._on_permissions_result,
                )
            except Exception:
                self._enable_sensors()
        else:
            self._enable_sensors()

    def _on_permissions_result(self, permissions, grants):
        Clock.schedule_once(lambda dt: self._enable_sensors())

    def _enable_sensors(self):
        if self.camera_widget is None:
            self._init_camera()
        if gps:
            try:
                gps.configure(on_location=self._on_gps_location, on_status=self._on_gps_status)
                gps.start(minTime=2000, minDistance=5)
            except Exception:
                pass
        if compass:
            try:
                compass.enable()
            except Exception:
                pass
        if accelerometer:
            try:
                accelerometer.enable()
            except Exception:
                pass

    def _on_gps_location(self, **kwargs):
        if "lat" in kwargs and "lon" in kwargs:
            Clock.schedule_once(lambda dt: self._set_location(kwargs))

    def _set_location(self, data):
        self.lat = float(data["lat"])
        self.lon = float(data["lon"])
        self.elevation = float(data.get("altitude") or 200.0)
        self.gps_active = True
        self.telemetry_label.text = self._format_telemetry()

    def _on_gps_status(self, stype, status):
        pass

    def _update_sensors(self, dt):
        """Works out where the BACK camera is pointing."""
        try:
            acc = accelerometer.acceleration
            ax, ay, az = [float(v) for v in acc[:3]]
        except Exception:
            return
        g = math.sqrt(ax * ax + ay * ay + az * az)
        if g == 0:
            return
        ux, uy, uz = ax / g, ay / g, az / g  # "up" direction
        self.altitude = math.degrees(math.asin(max(-1.0, min(1.0, -uz))))

        try:
            mx, my, mz = [float(v) for v in compass.field[:3]]
            # East = magnetic x up, North = up x East
            ex, ey, ez = my * uz - mz * uy, mz * ux - mx * uz, mx * uy - my * ux
            size = math.sqrt(ex * ex + ey * ey + ez * ez)
            if size > 0:
                ex, ey, ez = ex / size, ey / size, ez / size
                north_z = ux * ey - uy * ex
                self.azimuth = math.degrees(math.atan2(-ez, -north_z)) % 360.0
        except Exception:
            pass
        self.telemetry_label.text = self._format_telemetry()

    def _cardinal_direction(self, az):
        dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        return dirs[int((az + 22.5) // 45) % 8]

    def _format_telemetry(self):
        gps_tag = "GPS LIVE" if self.gps_active else "GPS READY"
        direction = self._cardinal_direction(self.azimuth)
        return (
            f"VYOM • {gps_tag} ({self.lat:.2f}°, {self.lon:.2f}°)\n"
            f"Heading: {self.azimuth:.0f}° {direction}  |  Sky Elevation: {self.altitude:.0f}°"
        )

    def _make_observer(self):
        obs = ephem.Observer()
        obs.lat = str(self.lat)
        obs.lon = str(self.lon)
        obs.elevation = self.elevation
        obs.date = datetime.datetime.utcnow()
        return obs

    def _angular_separation_deg(self, az1, alt1, az2, alt2):
        r_az1, r_alt1 = math.radians(az1), math.radians(alt1)
        r_az2, r_alt2 = math.radians(az2), math.radians(alt2)
        cos_sep = (
            math.sin(r_alt1) * math.sin(r_alt2)
            + math.cos(r_alt1) * math.cos(r_alt2) * math.cos(r_az1 - r_az2)
        )
        return math.degrees(math.acos(max(-1.0, min(1.0, cos_sep))))

    def scan_pointed_sky(self, *args):
        obs = self._make_observer()
        matches = []

        for name, body_cls in SOLAR_BODIES.items():
            body = body_cls()
            body.compute(obs)
            b_az = math.degrees(float(body.az))
            b_alt = math.degrees(float(body.alt))
            if b_alt > -2.0:
                sep = self._angular_separation_deg(self.azimuth, self.altitude, b_az, b_alt)
                constellation = ephem.constellation(body)[1]
                matches.append((sep, name.capitalize(), "Solar System", b_az, b_alt, constellation, body.mag))

        for star_name, const_name, ra, dec, mag, desc in BRIGHT_STARS:
            star = make_star(ra, dec)
            star.compute(obs)
            s_az = math.degrees(float(star.az))
            s_alt = math.degrees(float(star.alt))
            if s_alt > 0.0:
                sep = self._angular_separation_deg(self.azimuth, self.altitude, s_az, s_alt)
                matches.append((sep, star_name, f"Star in {const_name}", s_az, s_alt, const_name, mag))

        matches.sort(key=lambda x: x[0])
        direction = self._cardinal_direction(self.azimuth)

        if not matches:
            title = f"Sky Scan ({direction} • Alt {self.altitude:.0f}°)"
            body = "No planets or catalog stars are above the horizon right now."
        else:
            top = matches[:4]
            closest = top[0]
            title = f"{closest[1]} ({closest[5]}) • {direction}"
            lines = [
                f"Pointing: Azimuth {self.azimuth:.0f}° ({direction}), Altitude {self.altitude:.0f}°",
                f"Closest Match: {closest[1]} ({closest[2]}), {closest[0]:.1f}° from center, at Alt {closest[4]:.0f}°, Mag {closest[6]:.1f}.",
                "\nAlso near this part of the sky:",
            ]
            for sep, obj_name, kind, o_az, o_alt, const_n, mag in top[1:]:
                lines.append(f"• {obj_name} ({const_n}): {sep:.0f}° away, Alt {o_alt:.0f}°, Mag {mag:.1f}")
            body = "\n".join(lines)

        self.show_answer_card(title, body)

    def ask_about_pointed_sky(self, *args):
        self.open_search_modal(
            prefill=f"What is in the sky at {self._cardinal_direction(self.azimuth)} altitude {self.altitude:.0f}° right now?"
        )

    def open_search_modal(self, instance=None, prefill=""):
        modal = ModalView(size_hint=(1, 1), background_color=(0.01, 0.02, 0.06, 0.97))
        layout = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12))

        top_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44))
        heading = Label(
            text="THSF VYOM • SPACE SEARCH",
            bold=True,
            font_size=dp(16),
            color=(0.45, 0.85, 1.0, 1),
            halign="left",
            valign="middle",
        )
        heading.bind(size=heading.setter("text_size"))
        top_row.add_widget(heading)

        close_btn = Button(
            text="Back to Sky",
            size_hint=(None, None),
            size=(dp(105), dp(38)),
            background_normal="",
            background_color=(0.15, 0.25, 0.42, 1),
            color=(1, 1, 1, 1),
            font_size=dp(13),
        )
        close_btn.bind(on_release=modal.dismiss)
        top_row.add_widget(close_btn)
        layout.add_widget(top_row)

        search_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(52), spacing=dp(8))
        query_input = TextInput(
            text=prefill,
            hint_text="Ask: When will I see Jupiter?",
            multiline=False,
            font_size=dp(15),
            background_color=(0.08, 0.14, 0.26, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.4, 0.85, 1, 1),
            padding=[dp(12), dp(14)],
        )
        search_row.add_widget(query_input)

        ask_btn = RoundIconButton(
            text="➤",
            font_size=dp(22),
            size_hint=(None, None),
            size=(dp(52), dp(52)),
            bg_rgba=(0.05, 0.48, 0.98, 1),
            border_rgba=(0.75, 0.92, 1.0, 1),
        )
        search_row.add_widget(ask_btn)
        layout.add_widget(search_row)

        quick_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(36), spacing=dp(6))
        for sample in ["When will I see Jupiter?", "When will I see Sirius?", "What is a Black Hole?"]:
            chip = Button(
                text=sample,
                font_size=dp(11),
                background_normal="",
                background_color=(0.09, 0.20, 0.36, 1),
                color=(0.85, 0.95, 1, 1),
            )
            chip.bind(on_release=lambda btn, q=sample: setattr(query_input, "text", q))
            quick_row.add_widget(chip)
        layout.add_widget(quick_row)

        result_scroll = ScrollView(size_hint=(1, 1))
        result_label = self._wrapping_label(
            "Ask a space question, or ask when a planet or star will be visible from where you are.", dp(15)
        )
        result_scroll.add_widget(result_label)
        layout.add_widget(result_scroll)

        save_modal_btn = Button(
            text="Save This Answer Locally",
            font_name="DejaVuSans",
            size_hint=(1, None),
            height=dp(46),
            background_normal="",
            background_color=(0.08, 0.52, 0.95, 1),
            color=(1, 1, 1, 1),
            font_size=dp(15),
        )
        layout.add_widget(save_modal_btn)

        def run_query(*a):
            q = query_input.text.strip()
            if not q:
                return
            ans_title, ans_text = self._answer_space_or_visibility_query(q)
            self.last_answer_title = ans_title
            self.last_answer_body = ans_text
            result_label.text = f"{ans_title}\n\n{ans_text}"
            save_modal_btn.text = "Save This Answer Locally"

        def save_from_search(*a):
            if self.save_current_answer():
                save_modal_btn.text = "Saved ✓"

        ask_btn.bind(on_release=run_query)
        query_input.bind(on_text_validate=run_query)
        save_modal_btn.bind(on_release=save_from_search)

        if prefill:
            Clock.schedule_once(run_query, 0.1)

        modal.add_widget(layout)
        modal.open()

    def _rise_set_text(self, obs, body):
        try:
            next_rise = ephem.localtime(obs.next_rising(body)).strftime("%d %b %Y, %I:%M %p")
            next_set = ephem.localtime(obs.next_setting(body)).strftime("%d %b %Y, %I:%M %p")
            return f"Next Rise: {next_rise}\nNext Set: {next_set}"
        except (ephem.AlwaysUpError, ephem.NeverUpError):
            return "It does not rise or set where you are."

    def _answer_space_or_visibility_query(self, query):
        q_low = query.lower()
        obs = self._make_observer()

        for name, body_cls in SOLAR_BODIES.items():
            if name in q_low:
                body = body_cls()
                body.compute(obs)
                alt_deg = math.degrees(float(body.alt))
                az_deg = math.degrees(float(body.az))
                direction = self._cardinal_direction(az_deg)
                const_name = ephem.constellation(body)[1]
                mag = body.mag

                status = (
                    f"UP RIGHT NOW at Altitude {alt_deg:.1f}°, Azimuth {az_deg:.0f}° ({direction}) in {const_name}."
                    if alt_deg > 0
                    else f"Below your horizon now (Altitude {alt_deg:.1f}°) in {const_name}."
                )
                text = f"{status}\n\n{self._rise_set_text(obs, body)}\n\nMagnitude: {mag:.2f} | Constellation: {const_name}"
                return (f"{name.capitalize()} Visibility ({self.lat:.2f}°, {self.lon:.2f}°)", text)

        for star_name, const_name, ra, dec, mag, desc in BRIGHT_STARS:
            if star_name.lower() in q_low:
                star = make_star(ra, dec)
                star.compute(obs)
                alt_deg = math.degrees(float(star.alt))
                az_deg = math.degrees(float(star.az))
                direction = self._cardinal_direction(az_deg)
                status = (
                    f"UP RIGHT NOW at Altitude {alt_deg:.1f}°, Azimuth {az_deg:.0f}° ({direction})."
                    if alt_deg > 0
                    else f"Below your horizon now (Altitude {alt_deg:.1f}°)."
                )
                return (
                    f"{star_name} ({const_name})",
                    f"{desc}\n\n{status}\n\n{self._rise_set_text(obs, star)}\nApparent Magnitude: {mag:.2f}",
                )

        if any(w in q_low for w in ["tonight", "right now", "visible", "altitude", "azimuth", "sky"]):
            visible_items = []
            for name, body_cls in SOLAR_BODIES.items():
                if name == "sun":
                    continue
                b = body_cls()
                b.compute(obs)
                alt = math.degrees(float(b.alt))
                if alt > 5.0:
                    az = math.degrees(float(b.az))
                    visible_items.append(f"• {name.capitalize()}: Alt {alt:.0f}°, {self._cardinal_direction(az)} ({az:.0f}°)")
            for star_name, const_name, ra, dec, mag, _ in BRIGHT_STARS[:10]:
                s = make_star(ra, dec)
                s.compute(obs)
                alt = math.degrees(float(s.alt))
                if alt > 10.0:
                    az = math.degrees(float(s.az))
                    visible_items.append(f"• {star_name} ({const_name}): Alt {alt:.0f}°, {self._cardinal_direction(az)} ({az:.0f}°)")
            summary = "\n".join(visible_items) if visible_items else "No major planets or stars are high up right now."
            return (
                f"Sky Over Your Location ({self.lat:.2f}°, {self.lon:.2f}°)",
                f"Above your horizon now (daylight may hide them):\n\n{summary}",
            )

        for topic, explanation in SPACE_KNOWLEDGE.items():
            if topic in q_low:
                return (f"Space Guide: {topic.title()}", explanation)

        return (
            "THSF Vyom Offline Astronomy",
            f"Query: '{query}'\n\nTip: Ask about a planet, a bright star like Sirius or Vega, or a topic like Black Hole, Milky Way, ISS or Eclipse.",
        )

    def show_answer_card(self, title, body):
        self.last_answer_title = title
        self.last_answer_body = body
        self.card_title.text = title
        self.card_body.text = body
        self.save_note_btn.text = "Save Note"
        self.answer_card.opacity = 1
        self.answer_card.disabled = False

    def hide_answer_card(self, *args):
        self.answer_card.opacity = 0
        self.answer_card.disabled = True

    def _load_notes(self):
        if not os.path.exists(self.notes_file):
            return []
        try:
            with open(self.notes_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def save_current_answer(self, *args):
        if not self.last_answer_body:
            return False
        notes = self._load_notes()
        notes.insert(
            0,
            {
                "timestamp": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p"),
                "title": self.last_answer_title,
                "body": self.last_answer_body,
            },
        )
        try:
            os.makedirs(os.path.dirname(self.notes_file), exist_ok=True)
            with open(self.notes_file, "w", encoding="utf-8") as f:
                json.dump(notes[:50], f, ensure_ascii=False, indent=2)
            self.save_note_btn.text = "Saved ✓"
            return True
        except Exception:
            self.save_note_btn.text = "Error"
            return False

    def open_saved_notes_modal(self, *args):
        modal = ModalView(size_hint=(0.94, 0.85), background_color=(0.02, 0.05, 0.12, 0.97))
        layout = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))

        header = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(40))
        lbl = Label(text="Saved Stargazing Notes", bold=True, font_size=dp(17), color=(0.45, 0.85, 1, 1), halign="left")
        lbl.bind(size=lbl.setter("text_size"))
        header.add_widget(lbl)

        close_b = Button(text="Close", size_hint=(None, None), size=(dp(75), dp(36)), background_color=(0.2, 0.3, 0.45, 1))
        close_b.bind(on_release=modal.dismiss)
        header.add_widget(close_b)
        layout.add_widget(header)

        notes = self._load_notes()
        separator = "\n\n" + "-" * 28 + "\n\n"
        content_text = (
            separator.join([f"[{n['timestamp']}] {n['title']}\n{n['body']}" for n in notes])
            if notes
            else "No saved notes yet. Scan the sky or search a space topic, then save it."
        )

        scroll = ScrollView(size_hint=(1, 1))
        scroll.add_widget(self._wrapping_label(content_text, dp(14)))
        layout.add_widget(scroll)

        modal.add_widget(layout)
        modal.open()


if __name__ == "__main__":
    VyomApp().run()
