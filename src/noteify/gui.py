"""
Felhasználói felület a noteify programhoz
"""

from typing import Literal, TYPE_CHECKING
import tkinter as tk
import queue
import multiprocessing as mp


class Gui:
    def __init__(self, msgq: mp.Queue, repq: mp.Pipe) -> None:
        self.msgq: mp.Pipe = msgq
        self.repq: mp.Pipe = repq
        self.root: tk.Tk = tk.Tk()
        self.txt: tk.Text = tk.Text(self.root)
        self.btn: tk.Button = tk.Button(self.root, text="Ok")
        self.btn.bind('<Button-1>', self.on_btn)
        self.txt.pack()
        self.btn.pack()
        
    def start(self) -> None:
        self.poll()
        self.root.mainloop()

    def change_state(self, state: [tk.DISABLED, tk.NORMAL], title: str) -> None:
        self.root.title(title)
        self.txt.config(state=tk.NORMAL)
        if state == tk.DISABLED:
            self.txt.delete("1.0", tk.END)
            self.txt.insert(tk.INSERT, title)
        self.txt.config(state=state)
        self.btn.config(state=state)

    def print_text(self, text: str) -> None:
        state: Literal[tk.DISABLED, tk.NORMAL] = self.txt["state"]
        self.txt.config(state=tk.NORMAL)
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.INSERT, text)
        self.txt.config(state=state)

    def poll(self) -> None:
        self.root.after(3000, self.poll)
        while True:
            try:
                msg: str = self.msgq.get_nowait()
            except queue.Empty:
                return
            lock_msg: int = msg[0]
            if lock_msg:
                state: Literal[tk.DISABLED, tk.NORMAL]
                title: str
                state, title = msg[1:]
                self.change_state(state, title)
            else:
                self.print_text(msg[1])

    def on_btn(self, _: tk.Event) -> None:
        data: str = self.txt.get("1.0", tk.END)
        self.repq.put(data)


def start(msgq: mp.Queue, repq: mp.Pipe) -> None:
    gui: Gui = Gui(msgq, repq)
    gui.start()
