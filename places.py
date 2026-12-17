"""Place-name search (no map).

PlaceSearchEntry is an entry box that suggests places while you type.
  * Instant suggestions come from a built-in list of Nepal places (works offline).
  * Extra suggestions come from the free Photon (OpenStreetMap) search service
    when internet is available.
The user can pick a suggestion OR just type any text and book directly.
"""

import json
import threading
import urllib.parse
import urllib.request
import tkinter as tk
from tkinter import ttk

NEPAL_PLACES = [
    "Kathmandu", "Thamel, Kathmandu", "New Road, Kathmandu",
    "Durbar Marg, Kathmandu", "Baneshwor, Kathmandu", "Koteshwor, Kathmandu",
    "Maitighar, Kathmandu", "Balaju, Kathmandu", "Kalanki, Kathmandu",
    "Chabahil, Kathmandu", "Boudhanath, Kathmandu", "Pashupatinath, Kathmandu",
    "Swayambhunath, Kathmandu", "Tribhuvan International Airport, Kathmandu",
    "Lazimpat, Kathmandu", "Putalisadak, Kathmandu", "Kalimati, Kathmandu",
    "Lalitpur", "Patan Durbar Square, Lalitpur", "Jawalakhel, Lalitpur",
    "Kupondol, Lalitpur", "Pulchowk, Lalitpur", "Satdobato, Lalitpur",
    "Bhaktapur", "Bhaktapur Durbar Square", "Suryabinayak, Bhaktapur",
    "Kirtipur", "Budhanilkantha", "Kakani", "Nagarkot", "Dhulikhel",
    "Banepa", "Chandragiri", "Godawari",
    "Pokhara", "Lakeside, Pokhara", "Damside, Pokhara", "Pokhara Airport",
    "Chitwan", "Sauraha, Chitwan", "Bharatpur", "Narayanghat",
    "Butwal", "Bhairahawa", "Lumbini", "Birgunj", "Hetauda",
    "Biratnagar", "Dharan", "Itahari", "Janakpur", "Nepalgunj",
    "Dhangadhi", "Mahendranagar", "Gorkha", "Baglung", "Tansen, Palpa",
    "Bandipur", "Kakarbhitta", "Ilam", "Namche Bazaar", "Lukla",
]

PHOTON_URL = "https://photon.komoot.io/api/"
# minLon, minLat, maxLon, maxLat  (rough box around Nepal)
NEPAL_BBOX = "80.0,26.3,88.3,30.5"


def search_online(text, limit=6):
    """Search place names with Photon. Returns a list of labels ([] on failure)."""
    query = urllib.parse.urlencode({
        "q": text,
        "limit": limit * 2,
        "bbox": NEPAL_BBOX,
    })
    request = urllib.request.Request(
        PHOTON_URL + "?" + query,
        headers={"User-Agent": "RideNowStudentProject/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception:
        return []

    labels = []
    for feature in data.get("features", []):
        props = feature.get("properties", {})
        if props.get("country") not in (None, "Nepal"):
            continue
        parts = []
        for key in ("name", "street", "district", "city", "state"):
            value = props.get(key)
            if value and str(value) not in parts:
                parts.append(str(value))
        label = ", ".join(parts)
        if label and label not in labels:
            labels.append(label)
        if len(labels) >= limit:
            break
    return labels


def search_local(text, limit=6):
    text = text.lower().strip()
    if not text:
        return []
    starts = [p for p in NEPAL_PLACES if p.lower().startswith(text)]
    contains = [p for p in NEPAL_PLACES
                if text in p.lower() and p not in starts]
    return (starts + contains)[:limit]


class PlaceSearchEntry(tk.Frame):
    """Entry + suggestion list. Use .get() / .set() like a normal entry."""

    MIN_CHARS = 2
    DELAY_MS = 450

    def __init__(self, parent, bg="#F3F6FB", **kwargs):
        super().__init__(parent, bg=bg, **kwargs)

        self._token = 0
        self._after_id = None
        self._result = None          # (token, labels) written by worker thread
        self._silent = False         # True while we set the text ourselves

        self.var = tk.StringVar()
        self.entry = ttk.Entry(self, textvariable=self.var)
        self.entry.pack(fill="x")

        self.listbox = tk.Listbox(
            self,
            height=5,
            activestyle="dotbox",
            font=("Segoe UI", 10),
            relief="solid",
            borderwidth=1,
            exportselection=False,
        )

        self.var.trace_add("write", self._on_type)
        self.entry.bind("<Down>", self._focus_list)
        self.entry.bind("<Escape>", lambda e: self._hide())
        self.listbox.bind("<ButtonRelease-1>", self._choose)
        self.listbox.bind("<Return>", self._choose)
        self.listbox.bind("<Escape>", lambda e: self._hide())

    # ---- public ----
    def get(self):
        return self.var.get().strip()

    def set(self, text):
        self._silent = True
        self.var.set(text)
        self._silent = False
        self._hide()

    # ---- typing ----
    def _on_type(self, *_):
        if self._silent:
            return
        text = self.var.get().strip()
        self._token += 1

        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None

        if len(text) < self.MIN_CHARS:
            self._hide()
            return

        # instant offline suggestions
        self._show(search_local(text))

        # online suggestions after the user pauses typing
        token = self._token
        self._after_id = self.after(
            self.DELAY_MS, lambda: self._start_online(text, token)
        )

    def _start_online(self, text, token):
        self._after_id = None

        def work():
            labels = search_online(text)
            self._result = (token, text, labels)

        threading.Thread(target=work, daemon=True).start()
        self._poll(token)

    def _poll(self, token):
        # runs on the Tk thread, so widgets are only touched safely
        if token != self._token or not self.winfo_exists():
            return
        if self._result and self._result[0] == token:
            _, text, online = self._result
            self._result = None
            merged = search_local(text)
            for label in online:
                if label not in merged:
                    merged.append(label)
            self._show(merged[:8])
            return
        self.after(100, lambda: self._poll(token))

    # ---- list handling ----
    def _show(self, items):
        if not items:
            self._hide()
            return
        self.listbox.delete(0, tk.END)
        for item in items:
            self.listbox.insert(tk.END, item)
        self.listbox.configure(height=min(len(items), 6))
        if not self.listbox.winfo_ismapped():
            self.listbox.pack(fill="x")

    def _hide(self):
        if self.listbox.winfo_ismapped():
            self.listbox.pack_forget()

    def _focus_list(self, event=None):
        if self.listbox.winfo_ismapped():
            self.listbox.focus_set()
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(0)
            self.listbox.activate(0)
        return "break"

    def _choose(self, event=None):
        selection = self.listbox.curselection()
        if not selection:
            return
        self.set(self.listbox.get(selection[0]))
        self._token += 1            # cancel any running search
        self.entry.focus_set()
        self.entry.icursor(tk.END)
