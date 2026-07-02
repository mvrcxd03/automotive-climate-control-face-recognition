import tkinter as tk
import tkinter.ttk as ttk
import cv2
from PIL import Image, ImageTk

from simulation import simulate_step
from profiles import (
    load_profiles,
    list_drivers_for_dropdown,
    get_driver_setpoint,
    save_profiles,
    create_driver_profile,
)
from face_lbph import (
    load_model,
    predict_driver_id_with_model,
    enroll_samples,
    train_and_save_model,
)


class ClimateGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Panou climatizare auto")
        self.root.geometry("920x560")
        self.root.minsize(820, 500)

        # -----------------------
        # Valori initiale climatizare
        # -----------------------
        self.T_out = 10.0
        self.T_in = 23.0
        self.T_set = 22.0
        self.fan = 0.0
        self.heat = 0.0
        self.cool = 0.0

        self.T_MIN = 16.0
        self.T_MAX = 26.0

        # -----------------------
        # Profile soferi
        # -----------------------
        self.profiles = load_profiles()
        self.driver_items = []
        self.current_driver_id = None

        # -----------------------
        # Camera + model LBPH
        # -----------------------
        self.cap = cv2.VideoCapture(0)

        self.preview_width = 260
        self.preview_height = 180
        self.camera_frame = None
        self.camera_image = None

        self.recognizer, self.model_driver_ids = load_model()

        # Stabilizare recunoastere
        self.REQ_CONFIRM = 3
        self.last_seen_id = None
        self.same_id_count = 0
        self.FACE_INTERVAL_MS = 600

        # -----------------------
        # UI
        # -----------------------
        self._build_widgets()

        self.root.grid_columnconfigure(0, weight=1)  # labels
        self.root.grid_columnconfigure(1, weight=1)  # valori
        self.root.grid_columnconfigure(2, weight=0)  # butoane +/-
        self.root.grid_columnconfigure(3, weight=0)  # camera preview

        for r in range(0, 14):
            self.root.grid_rowconfigure(r, weight=1)

        # init dropdown
        self.refresh_driver_dropdown()

        # start loops
        self.update_driver_from_face()
        self.update_camera_preview()
        self.update_simulation()

        # cleanup
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_widgets(self):
        pad = {"padx": 12, "pady": 8}

        # Titlu
        title_label = tk.Label(
            self.root,
            text="Panou de control climatizare",
            font=("Segoe UI", 15, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=4, pady=(15, 10))

        # Sofer
        tk.Label(self.root, text="Șofer:", font=("Segoe UI", 14)).grid(
            row=1, column=0, sticky="w", **pad
        )

        self.driver_var = tk.StringVar(value="")
        self.driver_dropdown = ttk.Combobox(
            self.root,
            textvariable=self.driver_var,
            state="readonly",
            font=("Segoe UI", 12),
            width=24
        )
        self.driver_dropdown.grid(row=1, column=1, columnspan=2, sticky="ew", **pad)
        self.driver_dropdown.bind("<<ComboboxSelected>>", self.on_driver_selected)

        # Camera preview
        self.camera_label = tk.Label(
            self.root,
            bg="#111111",
            bd=2,
            relief="groove"
        )
        self.camera_label.grid(row=1, column=3, rowspan=5, padx=15, pady=10, sticky="ne")

        # Driver activ
        self.driver_label = tk.Label(
            self.root,
            text="Driver: -",
            font=("Segoe UI", 12)
        )
        self.driver_label.grid(row=2, column=0, columnspan=3, sticky="w", padx=12, pady=(0, 4))

        # Face status
        self.face_status_label = tk.Label(
            self.root,
            text="Face status: (init)",
            font=("Segoe UI", 11)
        )
        self.face_status_label.grid(row=3, column=0, columnspan=3, sticky="w", padx=12, pady=(0, 10))

        # T_set
        tk.Label(self.root, text="T_set (°C):", font=("Segoe UI", 16)).grid(
            row=4, column=0, sticky="w", **pad
        )

        self.tset_value_label = tk.Label(
            self.root,
            text=f"{self.T_set:.1f}",
            font=("Segoe UI", 18, "bold")
        )
        self.tset_value_label.grid(row=4, column=1, sticky="w", **pad)

        btn_frame = tk.Frame(self.root)
        btn_frame.grid(row=4, column=2, sticky="w", **pad)

        minus_button = tk.Button(btn_frame, text="-", width=4, command=self.decrease_setpoint)
        minus_button.pack(side="left", padx=4)

        plus_button = tk.Button(btn_frame, text="+", width=4, command=self.increase_setpoint)
        plus_button.pack(side="left", padx=4)

        # T_in
        tk.Label(self.root, text="T_in (°C):", font=("Segoe UI", 16)).grid(
            row=5, column=0, sticky="w", **pad
        )
        self.tin_value_label = tk.Label(self.root, text=f"{self.T_in:.2f}", font=("Segoe UI", 16))
        self.tin_value_label.grid(row=5, column=1, columnspan=2, sticky="w", **pad)

        # T_out
        tk.Label(self.root, text="T_out (°C):", font=("Segoe UI", 16)).grid(
            row=6, column=0, sticky="w", **pad
        )
        self.tout_value_label = tk.Label(self.root, text=f"{self.T_out:.2f}", font=("Segoe UI", 16))
        self.tout_value_label.grid(row=6, column=1, columnspan=2, sticky="w", **pad)

        # Heat
        tk.Label(self.root, text="Heat (%):", font=("Segoe UI", 16)).grid(
            row=7, column=0, sticky="w", **pad
        )
        self.heat_value_label = tk.Label(self.root, text=f"{self.heat:.1f}", font=("Segoe UI", 16))
        self.heat_value_label.grid(row=7, column=1, columnspan=2, sticky="w", **pad)

        # Fan
        tk.Label(self.root, text="Fan (%):", font=("Segoe UI", 16)).grid(
            row=8, column=0, sticky="w", **pad
        )
        self.fan_value_label = tk.Label(self.root, text=f"{self.fan:.1f}", font=("Segoe UI", 16))
        self.fan_value_label.grid(row=8, column=1, columnspan=2, sticky="w", **pad)

        # A/C
        tk.Label(self.root, text="A/C (%):", font=("Segoe UI", 16)).grid(
            row=9, column=0, sticky="w", **pad
        )
        self.cool_value_label = tk.Label(self.root, text=f"{self.cool:.1f}", font=("Segoe UI", 16))
        self.cool_value_label.grid(row=9, column=1, columnspan=2, sticky="w", **pad)

        # Buton inregistrare
        self.enroll_button = tk.Button(
            self.root,
            text="Înregistrează șofer nou",
            font=("Segoe UI", 12, "bold"),
            command=self.open_enroll_window
        )
        self.enroll_button.grid(row=11, column=0, columnspan=4, sticky="ew", padx=20, pady=(20, 15))

    # -----------------------
    # Profiles / dropdown
    # -----------------------
    def refresh_driver_dropdown(self):
        self.profiles = load_profiles()
        self.driver_items = list_drivers_for_dropdown()
        self.driver_dropdown["values"] = [name for (_id, name) in self.driver_items]

        if self.driver_items and not self.driver_var.get():
            self.driver_var.set(self.driver_items[0][1])
            self.apply_driver(self.driver_items[0][0])

    def on_driver_selected(self, event=None):
        selected_name = self.driver_var.get()
        for did, name in self.driver_items:
            if name == selected_name:
                self.apply_driver(did)
                break

    def apply_driver(self, driver_id: str):
        self.profiles = load_profiles()
        self.current_driver_id = driver_id
        self.T_set = float(get_driver_setpoint(driver_id, default=self.T_set))

        display_name = self.profiles.get(driver_id, {}).get("name", driver_id)
        self.driver_label.config(text=f"Driver: {display_name}")
        self.update_labels()

    # -----------------------
    # Face recognition loop
    # -----------------------
    def update_driver_from_face(self):
        try:
            if self.recognizer is None or self.model_driver_ids is None:
                self.face_status_label.config(text="Face status: Model NOT loaded")
                self.root.after(self.FACE_INTERVAL_MS, self.update_driver_from_face)
                return

            if self.cap is None or not self.cap.isOpened():
                self.face_status_label.config(text="Face status: Camera NOT opened")
                self.root.after(self.FACE_INTERVAL_MS, self.update_driver_from_face)
                return

            frame = self.camera_frame
            if frame is None:
                self.root.after(self.FACE_INTERVAL_MS, self.update_driver_from_face)
                return

            did, conf = predict_driver_id_with_model(
                self.recognizer,
                self.model_driver_ids,
                frame,
                threshold_conf=85.0
            )

            if did is None:
                self.face_status_label.config(text=f"Face status: Unknown (conf={conf:.1f})")
                self.last_seen_id = None
                self.same_id_count = 0
            else:
                if did == self.last_seen_id:
                    self.same_id_count += 1
                else:
                    self.last_seen_id = did
                    self.same_id_count = 1

                self.profiles = load_profiles()
                name = self.profiles.get(did, {}).get("name", did)

                self.face_status_label.config(
                    text=f"Face status: {name} (conf={conf:.1f}) [{self.same_id_count}/{self.REQ_CONFIRM}]"
                )

                if self.same_id_count >= self.REQ_CONFIRM and did != self.current_driver_id:
                    self.apply_driver(did)
                    self.driver_var.set(name)

        except Exception as e:
            self.face_status_label.config(text=f"Face status ERROR: {type(e).__name__}: {e}")

        self.root.after(self.FACE_INTERVAL_MS, self.update_driver_from_face)

    # -----------------------
    # Setpoint buttons
    # -----------------------
    def increase_setpoint(self):
        if self.T_set < self.T_MAX:
            self.T_set += 0.5
            if self.T_set > self.T_MAX:
                self.T_set = self.T_MAX
            self.update_labels()

    def decrease_setpoint(self):
        if self.T_set > self.T_MIN:
            self.T_set -= 0.5
            if self.T_set < self.T_MIN:
                self.T_set = self.T_MIN
            self.update_labels()

    def update_labels(self):
        self.tset_value_label.config(text=f"{self.T_set:.1f}")
        self.tin_value_label.config(text=f"{self.T_in:.2f}")
        self.tout_value_label.config(text=f"{self.T_out:.2f}")
        self.heat_value_label.config(text=f"{self.heat:.1f}")
        self.fan_value_label.config(text=f"{self.fan:.1f}")
        self.cool_value_label.config(text=f"{self.cool:.1f}")

    # -----------------------
    # Loop simulare
    # -----------------------
    def update_simulation(self):
        self.T_in, fan_raw, heat_raw, cool_raw = simulate_step(
            self.T_in, self.T_out, self.T_set, dt=0.2
        )

        alpha = 0.2
        self.fan = (1 - alpha) * self.fan + alpha * fan_raw
        self.heat = (1 - alpha) * self.heat + alpha * heat_raw
        self.cool = (1 - alpha) * self.cool + alpha * cool_raw

        self.update_labels()
        self.root.after(200, self.update_simulation)

    def on_close(self):
        try:
            if hasattr(self, "cap") and self.cap:
                self.cap.release()
        except Exception:
            pass
        self.root.destroy()

    # -----------------------
    # Enroll sofer nou
    # -----------------------
    def open_enroll_window(self):
        win = tk.Toplevel(self.root)
        win.title("Înregistrare șofer nou")
        win.geometry("420x300")
        win.minsize(380, 260)
        win.resizable(True, True)

        tk.Label(win, text="Nume afișat:", font=("Segoe UI", 12)).pack(pady=(15, 5))
        name_var = tk.StringVar()
        name_entry = tk.Entry(win, textvariable=name_var, font=("Segoe UI", 12))
        name_entry.pack(pady=5, padx=15, fill="x")
        name_entry.focus_set()

        tk.Label(win, text="Temperatura preferată (16–26°C):", font=("Segoe UI", 12)).pack(pady=(10, 5))
        t_var = tk.StringVar(value="22.0")
        t_entry = tk.Entry(win, textvariable=t_var, font=("Segoe UI", 12))
        t_entry.pack(pady=5, padx=15, fill="x")

        info = tk.Label(
            win,
            text="După confirmare, se deschide camera.\nSPACE salvează mostre, ESC iese.",
            font=("Segoe UI", 10)
        )
        info.pack(pady=(10, 5))

        def on_confirm():
            display_name = name_var.get().strip()
            if not display_name:
                info.config(text="Introdu un nume valid!")
                return

            try:
                setpoint = float(t_var.get().strip())
            except ValueError:
                setpoint = 22.0

            setpoint = max(16.0, min(26.0, setpoint))
            win.destroy()
            self.enroll_new_driver(display_name, setpoint)

        btn = tk.Button(
            win,
            text="Confirmă & pornește camera",
            font=("Segoe UI", 12, "bold"),
            command=on_confirm
        )
        btn.pack(pady=10)

    def enroll_new_driver(self, display_name: str, setpoint: float):
        try:
            self.enroll_button.config(state="disabled")
            self.face_status_label.config(text="Face status: Înrolare șofer... se deschide camera")

            self.profiles = load_profiles()
            driver_id, profile = create_driver_profile(display_name, setpoint)
            self.profiles[driver_id] = profile
            save_profiles(self.profiles)

            saved = enroll_samples(driver_id, num_samples=25)

            if saved < 8:
                self.face_status_label.config(text="Face status: Prea puține mostre. Încearcă iar (minim 10).")
                return

            self.face_status_label.config(text="Face status: Se antrenează modelul LBPH...")
            train_and_save_model()

            self.recognizer, self.model_driver_ids = load_model()
            self.refresh_driver_dropdown()

            self.apply_driver(driver_id)
            self.driver_var.set(display_name)

            self.face_status_label.config(text=f"Face status: Șofer nou adăugat: {display_name}")

        except Exception as e:
            self.face_status_label.config(text=f"Face status ERROR: {type(e).__name__}: {e}")

        finally:
            self.enroll_button.config(state="normal")

    # -----------------------
    # Camera preview
    # -----------------------
    def update_camera_preview(self):
        try:
            if self.cap is not None and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    frame = cv2.flip(frame, 1)
                    self.camera_frame = frame

                    frame_small = cv2.resize(frame, (self.preview_width, self.preview_height))
                    frame_rgb = cv2.cvtColor(frame_small, cv2.COLOR_BGR2RGB)

                    img = Image.fromarray(frame_rgb)
                    self.camera_image = ImageTk.PhotoImage(img)

                    self.camera_label.config(image=self.camera_image)
        except Exception:
            pass

        self.root.after(33, self.update_camera_preview)


if __name__ == "__main__":
    root = tk.Tk()
    app = ClimateGUI(root)
    root.mainloop()