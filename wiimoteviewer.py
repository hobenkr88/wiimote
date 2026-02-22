import wx
import threading
import zmq
import numpy as np

from wx import glcanvas
from OpenGL import GL
from OpenGL.arrays.arraydatatype import ArrayDatatype
import ctypes

import time

import wiimote

class WiimoteViewer(wx.Frame):
    def __init__(self, parent, title):
        super(WiimoteViewer, self).__init__(parent, title=title, size=(1200,600))

        self.wm = None
        self.wm_state = {

        }

        self.data_report_modes = [
            "Core Buttons",
            "Core Buttons and Accelerometer",
            "Core Buttons with 8 Extension bytes",
            "Core Buttons and Accelerometer with 12 IR bytes",
            "Core Buttons with 19 Extension bytes",
            "Core Buttons and Accelerometer with 16 Extension bytes",
            "Core Buttons with 10 IR bytes and 9 Extension bytes",
            "Core Buttons and Accelerometer with 10 IR bytes and 6 Extension Bytes",
            "21 Extension Bytes",
            "Interleaved Core Buttons and Accelerometer with 36 IR bytes"
        ]


        self.CreateEvents()
        self.InitUI()
        self.BindEvents()

        self.StartZMQ()

        self.StartThreads()

        self.accelerometer = {
            "x": AccelerometerAxis(),
            "y": AccelerometerAxis(),
            "z": AccelerometerAxis()
        }

        self.nunchuk_accelerometer = {
            "x": AccelerometerAxis(),
            "y": AccelerometerAxis(),
            "z": AccelerometerAxis()
        }

        self.nunchuk_joystick = {
            "x": AccelerometerAxis(),
            "y": AccelerometerAxis(),
            "z": None
        }

        self.Centre()
        self.Show()

        return None

    def CreateEvents(self):
        self.ID = {
            "COMBOBOX_REPORTMODE": wx.NewId(),

            "WM_STATE_TEXT": wx.NewId(),

            "BUTTON_CONNECT": wx.NewId(),
            "BUTTON_DISCONNECT": wx.NewId(),
            "BUTTON_SENDMESSAGE": wx.NewId(),
            "BUTTON1": wx.NewId(),
            "BUTTON2": wx.NewId(),
            "BUTTON3": wx.NewId()
        }
        #print(self.ID["BUTTON1"])

        return None

    def InitUI(self):
        self.panel = wx.Panel(self, -1)

        self.vbox = wx.BoxSizer(wx.VERTICAL)

        self.report_type_selector = wx.ComboBox(self.panel, self.ID['COMBOBOX_REPORTMODE'], choices=self.data_report_modes, value=self.data_report_modes[0], style=wx.CB_READONLY)
        self.vbox.Add(self.report_type_selector)



        self.hbox1 = wx.BoxSizer(wx.HORIZONTAL)
        self.hbox1.AddStretchSpacer(1)
        self.button_connect = wx.Button(self.panel, self.ID["BUTTON_CONNECT"], label="Connect")
        self.button_disconnect = wx.Button(self.panel, self.ID["BUTTON_DISCONNECT"], label="Disconnect")
        self.hbox1.Add(self.button_connect)
        self.hbox1.Add(self.button_disconnect)

        self.vbox.Add(self.hbox1)

        self.vbox.AddSpacer(10)
        self.vbox.Add(wx.StaticLine(self.panel, -1), flag=wx.EXPAND)
        self.vbox.AddSpacer(10)

        self.hbox2 = wx.BoxSizer(wx.HORIZONTAL)
        #state_string = "\n".join([str(key)+": "+str(self.wm_state[key]) for key in self.wm_state])
        self.state_text = wx.StaticText(self.panel, id=self.ID['WM_STATE_TEXT'], label='', name='test')
        self.hbox2.Add(self.state_text, flag=wx.EXPAND)

        self.hbox2.AddSpacer(10)
        self.hbox2.Add(wx.StaticLine(self.panel, -1, style=wx.LI_VERTICAL), flag=wx.EXPAND)
        self.hbox2.AddSpacer(10)

        self.accelerometer_canvas = OpenGLCanvas(self.panel)
        self.hbox2.Add(self.accelerometer_canvas)

        self.ir_canvas = OpenGLCanvas(self.panel)
        self.hbox2.Add(self.ir_canvas)

        self.hbox2.AddSpacer(10)
        self.hbox2.Add(wx.StaticLine(self.panel, -1, style=wx.LI_VERTICAL), flag=wx.EXPAND)
        self.hbox2.AddSpacer(10)

        self.nunchuk_canvas1 = OpenGLCanvas(self.panel)
        self.hbox2.Add(self.nunchuk_canvas1)

        self.nunchuk_canvas2 = OpenGLCanvas(self.panel)
        self.hbox2.Add(self.nunchuk_canvas2)

        self.vbox.Add(self.hbox2, proportion=1)

        #self.vbox.AddStretchSpacer(1)

        self.vbox.AddSpacer(10)
        self.vbox.Add(wx.StaticLine(self.panel, -1), flag=wx.EXPAND)
        self.vbox.AddSpacer(10)

        self.hbox3 = wx.BoxSizer(wx.HORIZONTAL)
        self.message_text_box = wx.TextCtrl(self.panel, -1)
        self.hbox3.Add(self.message_text_box, flag=wx.EXPAND)
        self.message_send_button = wx.Button(self.panel, id=self.ID["BUTTON_SENDMESSAGE"], label="Send")
        self.hbox3.Add(self.message_send_button)
        self.vbox.Add(self.hbox3)

        self.vbox.AddSpacer(10)
        self.vbox.Add(wx.StaticLine(self.panel, -1), flag=wx.EXPAND)
        self.vbox.AddSpacer(10)

        self.hbox4 = wx.BoxSizer(wx.HORIZONTAL)
        self.hbox4.AddStretchSpacer(1)
        self.button1 = wx.Button(self.panel, self.ID["BUTTON1"], label="Button1")
        self.button2 = wx.Button(self.panel, self.ID["BUTTON2"], label="Button2")
        self.button3 = wx.Button(self.panel, self.ID["BUTTON3"], label="Button3")
        self.hbox4.Add(self.button1)
        self.hbox4.Add(self.button2)
        self.hbox4.Add(self.button3)
        self.vbox.Add(self.hbox4)


        self.panel.SetSizer(self.vbox)

        return None

    def BindEvents(self):
        self.Bind(wx.EVT_CLOSE, self.OnCloseWindow)
        self.Bind(wx.EVT_COMBOBOX, self.OnSelectReportMode, id=self.ID["COMBOBOX_REPORTMODE"])
        self.Bind(wx.EVT_BUTTON, self.OnConnectWiimote, id=self.ID["BUTTON_CONNECT"])
        self.Bind(wx.EVT_BUTTON, self.OnDisconnectWiimote, id=self.ID["BUTTON_DISCONNECT"])
        self.Bind(wx.EVT_BUTTON, self.OnSendMessage, id=self.ID["BUTTON_SENDMESSAGE"])
        self.Bind(wx.EVT_BUTTON, self.OnButton1, id=self.ID["BUTTON1"])
        self.Bind(wx.EVT_BUTTON, self.OnButton2, id=self.ID["BUTTON2"])
        self.Bind(wx.EVT_BUTTON, self.OnButton3, id=self.ID["BUTTON3"])
        return None

    def StartZMQ(self):
        #self.zmq_context = zmq.Context.instance()
        #
        #self.receiver = self.zmq_context.socket(zmq.PAIR)
        #self.receiver.bind("inproc://bus")

        return None

    def StartThreads(self):
        self.opengl_update_stop_flag = threading.Event()
        self.opengl_update_thread = OpenGLUpdateThread(self.opengl_update_stop_flag, self.OnUpdateOpenGL)
        self.opengl_update_thread.start()
        return None

    def StopThreads(self):
        self.opengl_update_stop_flag.set()
        self.opengl_update_thread.join()
        self.opengl_update_thread = None
        return None

    def OnCloseWindow(self, event):
        self.StopThreads()
        self.DisconnectWiimote()
        self.Destroy()
        return None

    def OnSelectReportMode(self, event):
        report_mode = self.report_type_selector.GetValue()
        self.SetReportMode(report_mode)
        return None

    def OnConnectWiimote(self, event):
        self.ConnectWiimote()
        return None

    def OnDisconnectWiimote(self, event):
        self.DisconnectWiimote()
        return None

    def OnSendMessage(self, event):
        message = self.message_text_box.GetValue()
        if self.wm != None:
            self.wm.Write(message)
        return None

    def OnUpdateWiimoteState(self):
        wx.CallAfter(self.GetWiimoteState)
        return None

    def OnUpdateOpenGL(self):
        wx.CallAfter(self.UpdateOpenGL)
        return None

    def OnButton1(self, event):
        #self.wm.Write('a2 11 80')
        self.wm.WriteLeds([1,2,4])
        return None

    def OnButton2(self, event):
        self.wm.Write('a2 13 06')
        time.sleep(0.01)
        self.wm.Write('a2 1a 06')
        time.sleep(0.01)
        self.wm.Write('a2 16 04 b0 00 30 01 08 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00')
        time.sleep(0.01)
        self.wm.Write('a2 16 04 b0 00 00 09 00 00 00 00 00 00 90 00 c0 00 00 00 00 00 00 00')
        time.sleep(0.01)
        self.wm.Write('a2 16 04 b0 00 1a 02 40 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00')
        time.sleep(0.01)
        self.wm.Write('a2 16 04 b0 00 33 01 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00')
        time.sleep(0.01)
        self.wm.Write('a2 16 04 b0 00 30 01 08 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00')
        return None

    def OnButton3(self, event):

        return None

    def ConnectWiimote(self):
        if self.wm == None:
            report_mode = self.report_type_selector.GetValue()
            self.wm = wiimote.Wiimote(report_mode)

            self.wiimote_update_stop_flag = threading.Event()
            self.wiimote_update_thread = UpdateWiimoteStateThread(self.wiimote_update_stop_flag, self.OnUpdateWiimoteState)
            self.wiimote_update_thread.start()
        return None

    def DisconnectWiimote(self):
        if self.wm != None:
            self.wiimote_update_stop_flag.set()
            self.wiimote_update_thread.join()
            self.wiimote_update_thread = None

            self.wm.Disconnect()
            self.wm = None
        return None

    def SetReportMode(self, report_mode):
        if self.wm != None:
            self.wm.SetReportMode(report_mode)
        return None

    def GetWiimoteState(self):
        #print(self)
        if self.wm != None:
            self.wm_state = self.wm.GetState()
            state_string = "\n".join([str(key)+": "+str(self.wm_state[key]) for key in self.wm_state])

            #wx.CallAfter(self.state_text.SetLabel, state_string)
            #wx.CallAfter(self.panel.Layout)

            self.state_text.SetLabel(state_string)

            if "ACC_X" in self.wm_state:
                self.accelerometer['x'].AddPoint(self.wm_state["ACC_X"])
            if "ACC_Y" in self.wm_state:
                self.accelerometer['y'].AddPoint(self.wm_state["ACC_Y"])
            if "ACC_Z" in self.wm_state:
                self.accelerometer['z'].AddPoint(self.wm_state["ACC_Z"])

            if "NCHK_ACC_X" in self.wm_state:
                self.nunchuk_accelerometer['x'].AddPoint(self.wm_state["NCHK_ACC_X"])
            if "NCHK_ACC_Y" in self.wm_state:
                self.nunchuk_accelerometer['y'].AddPoint(self.wm_state["NCHK_ACC_Y"])
            if "NCHK_ACC_Z" in self.wm_state:
                self.nunchuk_accelerometer['z'].AddPoint(self.wm_state["NCHK_ACC_Z"])

            if "NCHK_JOY_X" in self.wm_state:
                self.nunchuk_joystick['x'].AddPoint(self.wm_state["NCHK_JOY_X"])
            if "NCHK_JOY_Y" in self.wm_state:
                self.nunchuk_joystick['y'].AddPoint(self.wm_state["NCHK_JOY_Y"])

            self.panel.Layout()

        return None

    def UpdateOpenGL(self):
        self.accelerometer_canvas.Render(self.accelerometer)
        self.nunchuk_canvas1.Render(self.nunchuk_accelerometer)
        self.nunchuk_canvas2.Render(self.nunchuk_joystick)
        return None

class OpenGLCanvas(glcanvas.GLCanvas):
    def __init__(self, parent):
        attrib_list = [glcanvas.WX_GL_RGBA, glcanvas.WX_GL_DOUBLEBUFFER, glcanvas.WX_GL_MAJOR_VERSION, 2, glcanvas.WX_GL_MINOR_VERSION, 1, glcanvas.WX_GL_BUFFER_SIZE, 8, glcanvas.WX_GL_DEPTH_SIZE, 12, 0, 0]
        super().__init__(parent, -1, attribList=attrib_list, size=(300,300))

        self.parent = parent

        self.context = glcanvas.GLContext(self)
        self.init = False

        self.accelerometer_data = {
            "x": None,
            "y": None,
            "z": None
        }

        self.Bind(wx.EVT_SIZE, self.OnSize)
        self.Bind(wx.EVT_PAINT, self.OnPaint)

        return None

    def InitGL(self):
        self.vertex_shader_code = """
            #version 120

            attribute vec2 position;

            uniform mat4 scaling;

            void main() {
                vec4 position2 = scaling * vec4(position.x, position.y, -0.5, 1.0);
                gl_Position = vec4(position2.x-1, position2.y-1, position2.z, position2.w);
            }
        """

        self.fragment_shader_code = """
            #version 120

            void main() {
                gl_FragColor = vec4(1,1,1,1);
            }
        """

        self.program = GL.glCreateProgram()

        self.vertex_shader = GL.glCreateShader(GL.GL_VERTEX_SHADER)
        self.fragment_shader = GL.glCreateShader(GL.GL_FRAGMENT_SHADER)

        GL.glShaderSource(self.vertex_shader, self.vertex_shader_code)
        GL.glShaderSource(self.fragment_shader, self.fragment_shader_code)

        GL.glCompileShader(self.vertex_shader)
        GL.glCompileShader(self.fragment_shader)

        GL.glAttachShader(self.program, self.vertex_shader)
        GL.glAttachShader(self.program, self.fragment_shader)

        GL.glLinkProgram(self.program)

        GL.glDetachShader(self.program, self.vertex_shader)
        GL.glDetachShader(self.program, self.fragment_shader)

        GL.glUseProgram(self.program)

        self.vertex_position_attribute = GL.glGetAttribLocation(self.program, "position")

        GL.glEnable(GL.GL_DEPTH_TEST)

        GL.glMatrixMode(GL.GL_PROJECTION)

        self.GenerateBuffers()
        self.SetUniforms()

        return None

    def GenerateBuffers(self):
        self.vao = GL.glGenVertexArrays(1)
        GL.glBindVertexArray(self.vao)

        self.vertex_buffer = GL.glGenBuffers(1)

        GL.glBindVertexArray(0)

        return None

    def OnSize(self, event):
        wx.CallAfter(self.SizeViewport)
        event.Skip()
        return None

    def SizeViewport(self):
        size = self.size = self.GetClientSize()
        self.SetCurrent(self.context)
        GL.glViewport(0, 0, size.width, size.height)
        return None

    def OnPaint(self, event):
        self.SetCurrent(self.context)
        if not self.init:
            self.InitGL()
            self.init = True

        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

        self.Draw()

        self.SwapBuffers()

        return None

    def Draw(self):
        self.DrawAxis('x')
        self.DrawAxis('y')
        self.DrawAxis('z')

        return None

    def DrawAxis(self, axis):
        if self.accelerometer_data[axis] != None:
            y_points = self.accelerometer_data[axis].GetPoints()
            x_points = np.array(range(0, len(y_points)), np.float32)

            #print(len(x_points))
            #print(len(y_points))

            vertices = [point for vertex in zip(x_points, y_points) for point in vertex]
            vertices = np.array(vertices, np.float32)
            #print(vertices)
            if len(vertices) < 2:
                return None
        else:
            return None

        GL.glBindVertexArray(self.vao)

        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.vertex_buffer)
        GL.glBufferData(GL.GL_ARRAY_BUFFER, ArrayDatatype.arrayByteCount(vertices), vertices, GL.GL_DYNAMIC_DRAW)

        #-----

        if self.vertex_position_attribute != -1:
            GL.glEnableVertexAttribArray(self.vertex_position_attribute)
            GL.glBindBuffer(GL.GL_ARRAY_BUFFER, self.vertex_buffer)
            GL.glVertexAttribPointer(self.vertex_position_attribute, 2, GL.GL_FLOAT, GL.GL_FALSE, 0, ctypes.c_void_p(0))

        GL.glDrawArrays(GL.GL_LINE_STRIP, 0, len(y_points))

        if self.vertex_position_attribute != -1:
            GL.glDisableVertexAttribArray(self.vertex_position_attribute)

        GL.glBindVertexArray(0)
        return None

    def SetUniforms(self):
        scaling_matrix = np.matrix([
            [1/128, 0, 0, 0],
            [0, 1/128, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], np.float32)
        scaling_uniform = GL.glGetUniformLocation(self.program, "scaling")
        GL.glUniformMatrix4fv(scaling_uniform, 1, True, scaling_matrix)

        return None

    def Render(self, accelerometer_data):
        #print('Render()')
        self.accelerometer_data = accelerometer_data
        if self.init:
            self.Refresh()
        return None

class AccelerometerAxis():
    def __init__(self):
        self.vertices = []
        self.length = 256

        return None

    def GetPoints(self):
        return np.array(self.vertices, np.float32)

    def AddPoint(self, point):
        #print(point)
        self.vertices.append(point)
        if len(self.vertices) > self.length:
            self.vertices.pop(0)
        return None



class UpdateWiimoteStateThread(threading.Thread):
    def __init__(self, stop_flag, callback):
        super().__init__()

        self.stopped = stop_flag
        self.callback = callback

        return None

    def run(self):
        while not self.stopped.wait(0.01):
            self.callback()

        return None

class OpenGLUpdateThread(threading.Thread):
    def __init__(self, stop_flag, callback):
        super().__init__()

        self.stopped = stop_flag
        self.callback = callback

        return None

    def run(self):
        while not self.stopped.wait(0.01):
            self.callback()
        return None

if __name__ == '__main__':
    app = wx.App()
    viewer = WiimoteViewer(None, 'WiimoteViewer')
    app.MainLoop()
