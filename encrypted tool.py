import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from cryptography.fernet import Fernet, InvalidToken


class CryptoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Crypto Tool (Fernet)")
        self.geometry("680x600")
        self.minsize(560, 520)
        self.columnconfigure(0, weight=1)

        # ---------- Key section ----------
        key_frame = ttk.LabelFrame(self, text="1. Secret key")
        key_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        key_frame.columnconfigure(0, weight=1)

        self.key_var = tk.StringVar()
        ttk.Entry(key_frame, textvariable=self.key_var, show="•").grid(
            row=0, column=0, sticky="ew", padx=8, pady=8)

        self.show_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(key_frame, text="Show", variable=self.show_var,
                        command=self.toggle_key).grid(row=0, column=1, padx=4)

        btns = ttk.Frame(key_frame)
        btns.grid(row=1, column=0, columnspan=2, sticky="w", padx=8, pady=(0, 8))
        ttk.Button(btns, text="Generate key", command=self.generate_key).pack(side="left")
        ttk.Button(btns, text="Save key...", command=self.save_key).pack(side="left", padx=6)
        ttk.Button(btns, text="Load key...", command=self.load_key).pack(side="left")
        self.key_entry = key_frame.winfo_children()[0]

        # ---------- Input ----------
        in_frame = ttk.LabelFrame(self, text="2. Input text (plain text or token)")
        in_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=6)
        in_frame.columnconfigure(0, weight=1)
        in_frame.rowconfigure(0, weight=1)
        self.input_box = tk.Text(in_frame, height=8, wrap="word")
        self.input_box.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.input_box.insert("1.0", "The dragon sleeps beneath the Moonlit Mountain.")

        # ---------- Actions ----------
        act = ttk.Frame(self)
        act.grid(row=2, column=0, pady=6)
        ttk.Button(act, text="🔒 Encrypt", command=self.encrypt).pack(side="left", padx=6)
        ttk.Button(act, text="🔓 Decrypt", command=self.decrypt).pack(side="left", padx=6)
        ttk.Button(act, text="Clear", command=self.clear).pack(side="left", padx=6)

        # ---------- Output ----------
        out_frame = ttk.LabelFrame(self, text="3. Result")
        out_frame.grid(row=3, column=0, sticky="nsew", padx=12, pady=6)
        out_frame.columnconfigure(0, weight=1)
        out_frame.rowconfigure(0, weight=1)
        self.output_box = tk.Text(out_frame, height=8, wrap="word", state="disabled")
        self.output_box.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ttk.Button(out_frame, text="Copy result", command=self.copy_result).grid(
            row=1, column=0, sticky="e", padx=8, pady=(0, 8))

        self.rowconfigure(1, weight=1)
        self.rowconfigure(3, weight=1)

        # ---------- Status bar ----------
        self.status = tk.StringVar(value="Generate or load a key to start.")
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w").grid(
            row=4, column=0, sticky="ew")

    # ---------- helpers ----------
    def toggle_key(self):
        self.key_entry.config(show="" if self.show_var.get() else "•")

    def set_output(self, text):
        self.output_box.config(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", text)
        self.output_box.config(state="disabled")

    def get_fernet(self):
        key = self.key_var.get().strip()
        if not key:
            messagebox.showwarning("No key", "Generate or load a key first.")
            return None
        try:
            return Fernet(key.encode())
        except (ValueError, TypeError):
            messagebox.showerror("Invalid key", "The key is not a valid Fernet key.")
            return None

    # ---------- key actions ----------
    def generate_key(self):
        self.key_var.set(Fernet.generate_key().decode())
        self.status.set("New key generated. Save it: without it you cannot decrypt.")

    def save_key(self):
        key = self.key_var.get().strip()
        if not key:
            messagebox.showwarning("No key", "There is no key to save.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".key",
                                            filetypes=[("Key file", "*.key")])
        if path:
            with open(path, "w") as f:
                f.write(key)
            self.status.set(f"Key saved to {path}")

    def load_key(self):
        path = filedialog.askopenfilename(filetypes=[("Key file", "*.key"), ("All", "*.*")])
        if path:
            with open(path) as f:
                self.key_var.set(f.read().strip())
            self.status.set(f"Key loaded from {path}")

    # ---------- crypto actions ----------
    def encrypt(self):
        fernet = self.get_fernet()
        if not fernet:
            return
        text = self.input_box.get("1.0", "end-1c")
        if not text:
            messagebox.showwarning("Empty", "Type some text to encrypt.")
            return
        self.set_output(fernet.encrypt(text.encode()).decode())
        self.status.set("Encrypted successfully.")

    def decrypt(self):
        fernet = self.get_fernet()
        if not fernet:
            return
        token = self.input_box.get("1.0", "end-1c").strip()
        try:
            self.set_output(fernet.decrypt(token.encode()).decode())
            self.status.set("Decrypted successfully.")
        except InvalidToken:
            self.set_output("")
            self.status.set("Failed: wrong key, or the token was tampered with.")
            messagebox.showerror("Decryption failed",
                                 "Wrong key, or the encrypted text was modified (tampering detected).")

    # ---------- misc ----------
    def copy_result(self):
        text = self.output_box.get("1.0", "end-1c")
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.status.set("Result copied to clipboard.")

    def clear(self):
        self.input_box.delete("1.0", "end")
        self.set_output("")
        self.status.set("Cleared.")


if __name__ == "__main__":
    CryptoApp().mainloop()