import tkinter as tk
from tkinter import messagebox

class LoginFrame(tk.Frame):
    def __init__(self, master, app, client, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app
        self.client = client

        tk.Label(self, text="Email:").grid(row=0, column=0)
        tk.Label(self, text="Username:").grid(row=1, column=0)
        tk.Label(self, text="Password:").grid(row=2, column=0)

        self.email = tk.StringVar()
        self.username = tk.StringVar()
        self.password = tk.StringVar()

        tk.Entry(self, textvariable=self.email).grid(row=0, column=1)
        tk.Entry(self, textvariable=self.username).grid(row=1, column=1)
        tk.Entry(self, textvariable=self.password, show="*").grid(row=2, column=1)

        tk.Button(self, text="Register", command=self.register).grid(row=3, column=0)
        tk.Button(self, text="Login", command=self.login).grid(row=3, column=1)

    def register(self):
        email = self.email.get()
        user = self.username.get()
        pw   = self.password.get()
        resp = self.client.send_cmd(f"REGISTER {email} {user} {pw}")
        messagebox.showinfo("REGISTER", resp)

    def login(self):
        email = self.email.get()
        pw    = self.password.get()
        resp  = self.client.send_cmd(f"LOGIN {email} {pw}")

        if resp.startswith("OK LOGIN SUCCESS"):
            username = resp.split()[3]
            self.app.current_email = email
            self.app.current_username = username
            self.app.show_main_frame()
        else:
            messagebox.showwarning("LOGIN", resp)
