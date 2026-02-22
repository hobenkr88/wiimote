import tkinter

import wiimote

class WiimoteViewer(tkinter.Frame):
    def __init__(self, master=None):
        tkinter.Frame.__init__(self, master, width=200, height=100)
        self.pack()
        self.CreateWidgets()

        self.wm = wiimote.Wiimote()

        return None

    def destroy(self):
        self.wm.Disconnect()
        return None

    def CreateWidgets(self):
        options = [
            "ONE", "TWO", "THREE"
        ]
        variable = tkinter.StringVar(self)
        variable.set(options[0])

        arguments = (self, variable) + tuple(options)
        print(arguments)

        menu = tkinter.OptionMenu(arguments)

        self.QUIT = tkinter.Button(self)
        self.QUIT["text"] = "QUIT"
        self.QUIT["fg"] = "red"
        self.QUIT["command"] = self.QUIT
        self.QUIT.pack({"side": "left"})

        self.test = tkinter.Button(self)
        self.test["text"] = "Test"
        self.test["command"] = self.Test
        self.test.pack({"side": "left"})

        return None

    def Test(self):
        return None

if __name__ == "__main__":
    root = tkinter.Tk()
    root.geometry("250x150+300+300")
    app = WiimoteViewer(master=root)
    app.mainloop()
    #root.destoy()
