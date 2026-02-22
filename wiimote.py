#!/usr/bin/python

import bluetooth
import threading
import select
import zmq
import binascii

from converters import int2str

class Wiimote():
    def __init__(self, report_mode):

        self.uuid = ""
        self.addr = "00:1E:35:21:5C:94"

        self.data_report_modes = {
            "Core Buttons": 0x30,
            "Core Buttons and Accelerometer": 0x31,
            "Core Buttons with 8 Extension bytes": 0x32,
            "Core Buttons and Accelerometer with 12 IR bytes": 0x33,
            "Core Buttons with 19 Extension bytes": 0x34,
            "Core Buttons and Accelerometer with 16 Extension bytes": 0x35,
            "Core Buttons with 10 IR bytes and 9 Extension bytes": 0x36,
            "Core Buttons and Accelerometer with 10 IR bytes and 6 Extension Bytes": 0x37,
            "21 Extension Bytes": 0x38,
            "Interleaved Core Buttons and Accelerometer with 36 IR bytes": 0x39
        }

        self.btn_defs = {
            "Core Buttons": {
                "BTN_1": 0x0002,
                "BTN_2": 0x0001,
                "BTN_A": 0x0008,
                "BTN_B": 0x0004,
                "BTN_UP": 0x0800,
                "BTN_DOWN": 0x0400,
                "BTN_LEFT": 0x0100,
                "BTN_RIGHT": 0x0200,
                "BTN_HOME": 0x0080,
                "BTN_MINUS": 0x0010,
                "BTN_PLUS": 0x1000
            },
            "Core Buttons and Accelerometer": {
                "BTN_1": 0x0002000000,
                "BTN_2": 0x0001000000,
                "BTN_A": 0x0008000000,
                "BTN_B": 0x0004000000,
                "BTN_UP": 0x0800000000,
                "BTN_DOWN": 0x0400000000,
                "BTN_LEFT": 0x0100000000,
                "BTN_RIGHT": 0x0200000000,
                "BTN_HOME": 0x0080000000,
                "BTN_MINUS": 0x0010000000,
                "BTN_PLUS": 0x1000000000,
                "ACC_X": 0xFF0000,
                "ACC_Y": 0x00FF00,
                "ACC_Z": 0x0000FF
            },
            "Core Buttons with 8 Extension bytes": {
                "BTN_1": 0x00020000000000000000,
                "BTN_2": 0x00010000000000000000,
                "BTN_A": 0x00080000000000000000,
                "BTN_B": 0x00040000000000000000,
                "BTN_UP": 0x08000000000000000000,
                "BTN_DOWN": 0x04000000000000000000,
                "BTN_LEFT": 0x01000000000000000000,
                "BTN_RIGHT": 0x02000000000000000000,
                "BTN_HOME": 0x00800000000000000000,
                "BTN_MINUS": 0x00100000000000000000,
                "BTN_PLUS": 0x10000000000000000000,
                "NCHK_ACC_X": 0x00000000FF0000000000,
                "NCHK_ACC_Y": 0x0000000000FF00000000,
                "NCHK_ACC_Z": 0x000000000000FF000000,
                "NCHK_JOY_X": 0x0000FF00000000000000,
                "NCHK_JOY_Y": 0x000000FF000000000000,
                "NCHK_BTN_C": 0x000000000000100000,
                "NCHK_BTN_Z": 0x000000000000010000

            },
            "Core Buttons and Accelerometer with 16 Extension bytes": {
                "BTN_1": 0x000200000000000000000000000000000000000000,
                "BTN_2": 0x000100000000000000000000000000000000000000,
                "BTN_A": 0x000800000000000000000000000000000000000000,
                "BTN_B": 0x000400000000000000000000000000000000000000,
                "BTN_UP": 0x080000000000000000000000000000000000000000,
                "BTN_DOWN": 0x040000000000000000000000000000000000000000,
                "BTN_LEFT": 0x010000000000000000000000000000000000000000,
                "BTN_RIGHT": 0x020000000000000000000000000000000000000000,
                "BTN_HOME": 0x008000000000000000000000000000000000000000,
                "BTN_MINUS": 0x001000000000000000000000000000000000000000,
                "BTN_PLUS": 0x100000000000000000000000000000000000000000,
                "ACC_X": 0xFF000000000000000000000000000000000000,
                "ACC_Y": 0x00FF0000000000000000000000000000000000,
                "ACC_Z": 0x0000FF00000000000000000000000000000000,
                "NCHK_ACC_X": 0x000000FF00000000000000000000000000,
                "NCHK_ACC_Y": 0x00000000FF000000000000000000000000,
                "NCHK_ACC_Z": 0x0000000000FF0000000000000000000000,
                "NCHK_JOY_X": 0x0000FF000000000000000000000000000000,
                "NCHK_JOY_Y": 0x000000FF0000000000000000000000000000,
                "NCHK_BTN_C": 0x0000000000000200000000000000000000,
                "NCHK_BTN_Z": 0x0000000000000100000000000000000000
            },
            "Core Buttons and Accelerometer with 10 IR bytes and 6 Extension Bytes": {
                "BTN_1": 0x000200000000000000000000000000000000000000,
                "BTN_2": 0x000100000000000000000000000000000000000000,
                "BTN_A": 0x000800000000000000000000000000000000000000,
                "BTN_B": 0x000400000000000000000000000000000000000000,
                "BTN_UP": 0x080000000000000000000000000000000000000000,
                "BTN_DOWN": 0x040000000000000000000000000000000000000000,
                "BTN_LEFT": 0x010000000000000000000000000000000000000000,
                "BTN_RIGHT": 0x020000000000000000000000000000000000000000,
                "BTN_HOME": 0x008000000000000000000000000000000000000000,
                "BTN_MINUS": 0x001000000000000000000000000000000000000000,
                "BTN_PLUS": 0x100000000000000000000000000000000000000000,
                "ACC_X": 0xFF000000000000000000000000000000000000,
                "ACC_Y": 0x00FF0000000000000000000000000000000000,
                "ACC_Z": 0x0000FF00000000000000000000000000000000,
                "IR_1": 0xFFFFFF00000000000000000000000000,
                "IR_2": 0xFFFFFFFFFFFFFFFFFFFF000000000000,
                "IR_3": 0xFFFFFFFFFFFFFFFFFFFF000000000000,
                "IR_4": 0xFFFFFFFFFFFFFFFFFFFF000000000000
            }

        }

        self.LedDefs = {
            "LED1": 0x10,
            "LED2": 0x20,
            "LED3": 0x40,
            "LED4": 0x80
        }

        self.nunchuk_connect_mask = 0xa120000000000091

        self.data_report_mode = report_mode

        self.state = {
            "BTN_1": False,
            "BTN_2": False,
            "BTN_A": False,
            "BTN_B": False,
            "BTN_UP": False,
            "BTN_DOWN": False,
            "BTN_LEFT": False,
            "BTN_RIGHT": False
        }

        self.StartZMQ()
        self.Connect()

        #while True:
        #    print(self.read_socket.recv(32))

        #self.Disconnect()

        return None

    def StartZMQ(self):
        self.zmq_context = zmq.Context.instance()

        self.zmq_sender = self.zmq_context.socket(zmq.PAIR)
        self.zmq_sender.connect("inproc://write_bus")

        return None

    def Connect(self):
        service_matches = bluetooth.find_service(address=self.addr)
        #service_matches = bluetooth.find_service()
        print(service_matches)
        first_match = service_matches[0]

        #print('------------------------------')
        #print(service_matches)
        #print('------------------------------')
        #print("host: "+str(first_match['host']))
        #print("port: "+str(first_match['port']))

        host = first_match['host']
        port = first_match['port']

        #self.write_socket = bluetooth.BluetoothSocket(bluetooth.L2CAP)
        #self.write_socket.connect((host, 0x11))

        #self.read_socket = bluetooth.BluetoothSocket(bluetooth.L2CAP)
        #self.read_socket.connect((host, 0x13))

        # Initialize
        #self.write_socket.send(b'\xA2\x12\x00\x33')

        # Turn on LED1
        #self.write_socket.send(b'\xA2\x11\x10')

        self.write_thread_stop = threading.Event()
        self.write_thread = WriteThread(self.write_thread_stop, self.zmq_context, self.WriteCallback, host)
        self.write_thread.start()

        self.read_thread_stop = threading.Event()
        self.read_thread = ReadThread(self.read_thread_stop, self.zmq_context, self.ReadCallback, host)
        self.read_thread.start()

        return None

    def Disconnect(self):
        print('disconnecting')

        self.read_thread_stop.set()
        self.write_thread_stop.set()

        self.read_thread.join()
        self.write_thread.join()

        self.read_thread = None
        self.write_thread = None

        return None

    def ConnectNunchuk(self):
        self.Write('a2 16 04 a4 00 f0 01 55 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00')
        self.Write('a2 16 04 a4 00 fb 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00')
        return None

    def DisconnectNunchuk(self):
        return None

    def WriteLeds(self, leds):
        led_value = 0x00
        if 1 in leds:
            led_value |= self.LedDefs["LED1"]
        if 2 in leds:
            led_value |= self.LedDefs["LED2"]
        if 3 in leds:
            led_value |= self.LedDefs["LED3"]
        if 4 in leds:
            led_value |= self.LedDefs["LED4"]

        #print(hex(led_value))

        led_hex_str = int2str(led_value, 16, 2)
        #print(led_hex_str)

        led_data = 'a2 11 '+led_hex_str
        #print(led_data)
        self.Write(led_data)
        return None

    def WriteCallback(self):
        return None

    def ReadCallback(self, data):
        temp_string = binascii.b2a_hex(data).decode()
        data_string = " ".join([temp_string[i:i+2] for i in range(0, len(temp_string), 2)])
        #print(data_string)

        report_type = int(data_string[3:5], 16)
        report_data = data_string[6:]
        report_data_hex = int("".join(report_data.split(" ")), 16)
        #print(report_data)

        if (report_data_hex & self.nunchuk_connect_mask) == self.nunchuk_connect_mask:
            self.ConnectNunchuk()

        if report_type == self.data_report_modes["Core Buttons"]:
            for btn in self.btn_defs[self.data_report_mode]:
                if (int(hex(data[2]*0x100 + data[3]), 16) & self.btn_defs[self.data_report_mode][btn]) == self.btn_defs[self.data_report_mode][btn]:
                    self.state[btn] = True
                else:
                    self.state[btn] = False

        # FIXME: switch from data_report_mode string to hex value in self.btn_defs
        if report_type == self.data_report_modes["Core Buttons and Accelerometer"]:
            for input_source in self.btn_defs[self.data_report_mode]:
                #print(input_source)
                if input_source.startswith("BTN"):
                    #if input_source == "BTN_A":
                    #    print(self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                        self.state[input_source] = True
                    else:
                        self.state[input_source] = False
                if input_source.startswith("ACC"):
                    acc_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "ACC_X":
                        acc_value /= (16**4)
                    if input_source == "ACC_Y":
                        acc_value /= (16**2)
                    self.state[input_source] = int(acc_value)

        if report_type == self.data_report_modes["Core Buttons with 8 Extension bytes"]:
            for input_source in self.btn_defs[self.data_report_mode]:
                #print(input_source)
                if input_source.startswith("BTN"):
                    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                        self.state[input_source] = True
                    else:
                        self.state[input_source] = False
                if input_source.startswith("NCHK_ACC"):
                    acc_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "NCHK_ACC_X":
                        acc_value /= (16**10)
                    if input_source == "NCHK_ACC_Y":
                        acc_value /= (16**8)
                    if input_source == "NCHK_ACC_Z":
                        acc_value /= (16**24)
                    self.state[input_source] = int(acc_value)
                if input_source.startswith("NCHK_JOY"):
                    joy_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "NCHK_JOY_X":
                        joy_value /= (16**14)
                    if input_source == "NCHK_JOY_Y":
                        joy_value /= (16**12)
                    self.state[input_source] = int(joy_value)
                if input_source.startswith("NCHK_BTN"):
                    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                        self.state[input_source] == True
                    else:
                        self.state[input_source] == False

        if report_type == self.data_report_modes["Core Buttons and Accelerometer with 12 IR bytes"]:
            pass

        if report_type == self.data_report_modes["Core Buttons with 19 Extension bytes"]:
            pass

        if report_type == self.data_report_modes["Core Buttons and Accelerometer with 16 Extension bytes"]:
            for input_source in self.btn_defs[self.data_report_mode]:
                #print(input_source)
                if input_source.startswith("BTN"):
                    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                        self.state[input_source] = True
                    else:
                        self.state[input_source] = False
                if input_source.startswith("ACC"):
                    acc_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "ACC_X":
                        acc_value /= (16**36)
                    if input_source == "ACC_Y":
                        acc_value /= (16**34)
                    if input_source == "ACC_Z":
                        acc_value /= (16**32)
                    self.state[input_source] = int(acc_value)
                if input_source.startswith("NCHK_ACC"):
                    acc_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "NCHK_ACC_X":
                        acc_value /= (16**26)
                    if input_source == "NCHK_ACC_Y":
                        acc_value /= (16**24)
                    if input_source == "NCHK_ACC_Z":
                        acc_value /= (16**22)
                    self.state[input_source] = int(acc_value)
                if input_source.startswith("NCHK_JOY"):
                    joy_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "NCHK_JOY_X":
                        joy_value /= (16**30)
                    if input_source == "NCHK_JOY_Y":
                        joy_value /= (16**28)
                    self.state[input_source] = int(joy_value)
                if input_source.startswith("NCHK_BTN"):
                    #print(input_source)
                    #self.state["input_source"] = "10"
                    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                        self.state[input_source] = True
                    else:
                        self.state[input_source] = False

        if report_type == self.data_report_modes["Core Buttons with 10 IR bytes and 9 Extension bytes"]:
            pass

        if report_type == self.data_report_modes["Core Buttons and Accelerometer with 10 IR bytes and 6 Extension Bytes"]:
            for input_source in self.btn_defs[self.data_report_mode]:
                #print(input_source)
                if input_source.startswith("BTN"):
                    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                        self.state[input_source] = True
                    else:
                        self.state[input_source] = False
                if input_source.startswith("ACC"):
                    acc_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                    if input_source == "ACC_X":
                        acc_value /= (16**36)
                    if input_source == "ACC_Y":
                        acc_value /= (16**34)
                    if input_source == "ACC_Z":
                        acc_value /= (16**32)
                    self.state[input_source] = int(acc_value)
                if input_source.startswith("IR"):
                    if input_source == "IR_1":
                        ir_data = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                        #print(hex(ir_data))
                        ir_data /= (16**26)
                        ir_data = int(ir_data)
                        #print(hex(ir_data))

                        #print('-----')
                        ir_x1 = int((ir_data & 0xff))
                        #print(ir_x1)
                        ir_x2 = int((ir_data & 0x300000)/(2**12))
                        #print(ir_x2)
                        ir_x = ir_x1 + ir_x2
                        #print('-----')

                        ir_y1 = int((ir_data & 0xff00)/(16**2))
                        ir_y2 = int((ir_data & 0xc00000)/(2**14))
                        ir_y = ir_y1 + ir_y2

                        #print([hex(ir_x), hex(ir_y)])

                        self.state["IR_1_X"] = ir_x
                        self.state["IR_1_Y"] = ir_y

                #if input_source.startswith("NCHK_ACC"):
                #    acc_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                #    if input_source == "NCHK_ACC_X":
                #        acc_value /= (16**1)
                #    if input_source == "NCHK_ACC_Y":
                #        acc_value /= (16**1)
                #    if input_source == "NCHK_ACC_Z":
                #        acc_value /= (16**1)
                #    self.state[input_source] = int(acc_value)
                #if input_source.startswith("NCHK_JOY"):
                #    joy_value = (self.btn_defs[self.data_report_mode][input_source] & report_data_hex)
                #    if input_source == "NCHK_JOY_X":
                #        joy_value /= (16**1)
                #    if input_source == "NCHK_JOY_Y":
                #        joy_value /= (16**1)
                #    self.state[input_source] = int(joy_value)
                #if input_source.startswith("NCHK_BTN"):
                #    #print(input_source)
                #    if (self.btn_defs[self.data_report_mode][input_source] & report_data_hex) == self.btn_defs[self.data_report_mode][input_source]:
                #        self.state[input_source] = True
                #    else:
                #        self.state[input_source] = False

        if report_type == self.data_report_modes["21 Extension Bytes"]:
            pass

        if report_type == self.data_report_modes["Interleaved Core Buttons and Accelerometer with 36 IR bytes"]:
            pass




        return None

    def UpdateState(self):
        return None

    def GetState(self):
        return self.state

    def Read(self):

        return None

    def Write(self, message):
        message_no_space = "".join([digit for digit in message.split(' ')])
        #print(message_no_space)
        data = binascii.a2b_hex(message_no_space)

        self.zmq_sender.send(data)
        return None

    def SetReportMode(self, report_mode):
        report_code = self.data_report_modes[report_mode]
        self.Write('A2 12 00 '+format(report_code, 'x'))

        self.data_report_mode = report_mode
        return None

class WriteThread(threading.Thread):
    def __init__(self, stop_flag, zmq_context, callback, host):
        super().__init__()

        self.stop_flag = stop_flag
        self.zmq_context = zmq_context
        self.callback = callback
        self.host = host

        return None

    def __del__(self):
        print('closing write thread')
        return None

    def run(self):
        self.write_socket = bluetooth.BluetoothSocket(bluetooth.L2CAP)
        self.write_socket.connect((self.host, 0x11))

        # Initialize
        self.write_socket.send(b'\xA2\x12\x00\x33')

        # Turn on LED1
        self.write_socket.send(b'\xA2\x11\x10')

        self.receiver = self.zmq_context.socket(zmq.PAIR)
        self.receiver.bind("inproc://write_bus")

        while not self.stop_flag.wait(0.1):
            try:
                msg = self.receiver.recv(flags=zmq.NOBLOCK)
                self.write_socket.send(msg)
            except:
                pass

        self.receiver.close()

        self.write_socket.close()

class ReadThread(threading.Thread):
    def __init__(self, stop_flag, zmq_context, callback, host):
        super().__init__()

        self.stop_flag = stop_flag
        self.zmq_context = zmq_context
        self.callback = callback
        self.host = host

        return None

    def __del__(self):
        print('Closing read thread')
        return None

    def run(self):
        self.read_socket = bluetooth.BluetoothSocket(bluetooth.L2CAP)
        #self.read_socket.setblocking(0)
        self.read_socket.connect((self.host, 0x13))
        #self.read_socket.setblocking(0)
        self.read_socket.settimeout(0)

        while not self.stop_flag.wait(0.01):
            #print('read loop')
            #print('1')
            #ready = select.select([self.read_socket], [], [], 1)
            #print('2')
            try:
                data = self.read_socket.recv(1024)
                self.callback(data)
            except:
                pass
            #if ready:
            #    print('3')
            #    data = self.read_socket.recv(1024)
            #    print('4')
            #    print(data)

        self.read_socket.close()



if __name__ == "__main__":
    wiimote = Wiimote()
