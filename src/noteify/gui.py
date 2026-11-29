"""
Felhasználói felület a noteify programhoz
"""

from typing import Literal, TYPE_CHECKING
import tkinter as tk
import queue
import multiprocessing as mp
import os
import signal
from enum import IntEnum


STAGES = "Hangfájl feldolgozása...", "Leirat szerkesztése", "Kulcsszavazás...", \
         "Kulcsszavak szerkesztése", "Összefoglaló készítése...", "Összefoglaló szerkesztése"

class MsgType(IntEnum):
    PRINT = 0
    UNLOCK = 1

class Gui:
    def __init__(self, msgq: mp.Queue, repq: mp.Pipe) -> None:
        self.stage = 0
        self.msgq: mp.Pipe = msgq # bejövő üzenetek sora
        self.repq: mp.Pipe = repq # kimenő üzenetek sora
        self.root: tk.Tk = tk.Tk()
        self.txt: tk.Text = tk.Text(self.root)
        self.btn: tk.Button = tk.Button(self.root, text="Ok")
        self.btn.bind('<Button-1>', self.on_btn)
        self.txt.pack()
        self.btn.pack()
        
    def start(self) -> None:
        self.print(STAGES[self.stage])
        self.lock()
        self.set_title(STAGES[self.stage])
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit_btn)
        self.set_poll()
        self.root.mainloop()

    def lock(self) -> None:
        self.txt.config(state=tk.DISABLED)
        self.btn.config(state=tk.DISABLED)

    def unlock(self) -> None:
        self.txt.config(state=tk.NORMAL)
        self.btn.config(state=tk.NORMAL)

    def print(self, text: str) -> None:
        state: Literal[tk.DISABLED, tk.NORMAL] = self.txt["state"]
        self.txt.config(state=tk.NORMAL)
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.INSERT, text)
        self.txt.config(state=state)

    def set_title(self, title: str) -> None:
        self.root.title(title)

    def set_poll(self) -> None:

        """
        Polling időzítése.
        """

        self.root.after(1000, self.on_poll)

    def on_poll(self) -> None:

        """
        Poll esemény kezelője. Ellenrőrzi a bejövő üzenetsor tartalmát.
        Majd annak megfelelő beállításokat tesz.
        """

        while True:
            try:
                msg: str = self.msgq.get_nowait()
            except queue.Empty:
                self.set_poll()
                return

            msg_type: MsgType = msg[0]
            if msg_type == MsgType.UNLOCK:
                self.next_stage()
                self.set_title(STAGES[self.stage])
                self.unlock()
            else:
                self.print(msg[1])
                self.set_poll()

    def next_stage(self) -> None:

        """
        """

        self.stage += 1

    def on_btn(self, _: tk.Event) -> None:

        """
        Jóváhagyás gomb eseménykezelője. 
        A következő állapotba löki, majd letiltja a GUI-t.
        Elküldi a szövegdoboz tartalmát a főprocesszusnak.
        """

        data: str = self.txt.get("1.0", tk.END)
        self.next_stage()
        if self.stage < len(STAGES):
            self.set_title(STAGES[self.stage])
            self.print(STAGES[self.stage])
        self.lock()
        self.repq.put(data)
        self.set_poll()

    def on_exit_btn(self) -> None:

        """
        Ablak bezárás gombjának eseménykezelője.
        Az ablak bezárása mellett a szülőnek is megszakítást küld.
        """

        self.root.destroy()
        os.kill(os.getppid(), signal.SIGTERM)

def start(msgq: mp.Queue, repq: mp.Pipe) -> None:
    gui: Gui = Gui(msgq, repq)
    gui.start()
