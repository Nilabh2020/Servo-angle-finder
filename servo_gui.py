import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports
import json
import os

class ServoControlGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Servo Motor Control")
        self.root.geometry("800x600")
        self.root.configure(bg="#2b2b2b")

        self.serial_port = None
        self.motor_configs = {}
        self.config_file = "motor_config.json"
        self.update_timers = {}

        self.load_config()
        self.create_widgets()

    def load_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                self.motor_configs = json.load(f)

    def save_config(self):
        with open(self.config_file, 'w') as f:
            json.dump(self.motor_configs, f, indent=2)

    def create_widgets(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background="#2b2b2b")
        style.configure("TLabel", background="#2b2b2b", foreground="white", font=("Arial", 10))
        style.configure("TButton", background="#4CAF50", foreground="white", font=("Arial", 10))
        style.map("TButton", background=[("active", "#45a049")])

        connection_frame = ttk.Frame(self.root, padding="10")
        connection_frame.pack(fill=tk.X)

        ttk.Label(connection_frame, text="COM Port:").pack(side=tk.LEFT, padx=5)

        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(connection_frame, textvariable=self.port_var, width=15)
        self.port_combo.pack(side=tk.LEFT, padx=5)
        self.refresh_ports()

        ttk.Button(connection_frame, text="Refresh", command=self.refresh_ports).pack(side=tk.LEFT, padx=5)
        ttk.Button(connection_frame, text="Connect", command=self.connect_serial).pack(side=tk.LEFT, padx=5)
        ttk.Button(connection_frame, text="Disconnect", command=self.disconnect_serial).pack(side=tk.LEFT, padx=5)

        self.status_label = ttk.Label(connection_frame, text="Disconnected", foreground="red")
        self.status_label.pack(side=tk.LEFT, padx=20)

        config_frame = ttk.LabelFrame(self.root, text="Add/Edit Motor", padding="10")
        config_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(config_frame, text="Motor Name:").grid(row=0, column=0, padx=5, pady=5)
        self.motor_name_entry = ttk.Entry(config_frame, width=20)
        self.motor_name_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(config_frame, text="Channel (0-15):").grid(row=0, column=2, padx=5, pady=5)
        self.channel_entry = ttk.Entry(config_frame, width=10)
        self.channel_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Button(config_frame, text="Add Motor", command=self.add_motor).grid(row=0, column=4, padx=5, pady=5)
        ttk.Button(config_frame, text="Remove Motor", command=self.remove_motor).grid(row=0, column=5, padx=5, pady=5)

        control_frame = ttk.LabelFrame(self.root, text="Motor Control", padding="10")
        control_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        canvas = tk.Canvas(control_frame, bg="#2b2b2b", highlightthickness=0)
        scrollbar = ttk.Scrollbar(control_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.refresh_motor_controls()

    def refresh_ports(self):
        ports = serial.tools.list_ports.comports()
        port_list = [port.device for port in ports]
        self.port_combo['values'] = port_list
        if port_list:
            self.port_combo.current(0)

    def connect_serial(self):
        try:
            port = self.port_var.get()
            self.serial_port = serial.Serial(port, 9600, timeout=1)
            self.status_label.config(text="Connected", foreground="green")
            messagebox.showinfo("Success", f"Connected to {port}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to connect: {str(e)}")

    def disconnect_serial(self):
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
            self.status_label.config(text="Disconnected", foreground="red")
            messagebox.showinfo("Info", "Disconnected")

    def add_motor(self):
        name = self.motor_name_entry.get().strip()
        channel = self.channel_entry.get().strip()

        if not name or not channel:
            messagebox.showwarning("Warning", "Please enter both name and channel")
            return

        try:
            channel = int(channel)
            if channel < 0 or channel > 15:
                messagebox.showwarning("Warning", "Channel must be between 0 and 15")
                return
        except ValueError:
            messagebox.showwarning("Warning", "Channel must be a number")
            return

        self.motor_configs[name] = {"channel": channel, "angle": 90}
        self.save_config()
        self.refresh_motor_controls()
        self.motor_name_entry.delete(0, tk.END)
        self.channel_entry.delete(0, tk.END)

    def remove_motor(self):
        name = self.motor_name_entry.get().strip()
        if name in self.motor_configs:
            del self.motor_configs[name]
            self.save_config()
            self.refresh_motor_controls()
            self.motor_name_entry.delete(0, tk.END)
            messagebox.showinfo("Success", f"Removed motor: {name}")
        else:
            messagebox.showwarning("Warning", "Motor not found")

    def refresh_motor_controls(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        for idx, (name, config) in enumerate(self.motor_configs.items()):
            frame = ttk.Frame(self.scrollable_frame, padding="5")
            frame.grid(row=idx, column=0, sticky="ew", pady=5)

            ttk.Label(frame, text=f"{name} (CH{config['channel']}):",
                     font=("Arial", 11, "bold"), width=20).pack(side=tk.LEFT, padx=5)

            angle_var = tk.IntVar(value=config['angle'])

            scale = ttk.Scale(frame, from_=0, to=180, orient=tk.HORIZONTAL,
                            variable=angle_var, length=300,
                            command=lambda v, n=name, av=angle_var: self.update_angle(n, av))
            scale.pack(side=tk.LEFT, padx=5)

            angle_label = ttk.Label(frame, text=f"{config['angle']}°", width=5)
            angle_label.pack(side=tk.LEFT, padx=5)

            angle_var.trace_add("write", lambda *args, al=angle_label, av=angle_var:
                              al.config(text=f"{av.get()}°"))

    def update_angle(self, motor_name, angle_var):
        angle = angle_var.get()
        self.motor_configs[motor_name]['angle'] = angle
        self.save_config()

        if motor_name in self.update_timers:
            self.root.after_cancel(self.update_timers[motor_name])

        self.update_timers[motor_name] = self.root.after(100, lambda: self.send_angle(motor_name, angle))

    def send_angle(self, motor_name, angle):
        if self.serial_port and self.serial_port.is_open:
            try:
                channel = self.motor_configs[motor_name]['channel']
                command = f"{channel},{angle}\n"
                self.serial_port.write(command.encode())
            except:
                pass

if __name__ == "__main__":
    root = tk.Tk()
    app = ServoControlGUI(root)
    root.mainloop()