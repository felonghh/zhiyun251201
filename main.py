#是否循环运行 
isRunning = False
#是否在长泵水
isPumpingLong = False

#记录现在连接到了哪一个串口？正在处理的串口，所有的输入输出都是在这个串口上。
numConTo = 0

# 预定义HEX字符查找表
hexTable = [
    "00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "0A", "0B", "0C", "0D", "0E", "0F",
    "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "1A", "1B", "1C", "1D", "1E", "1F",
    "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "2A", "2B", "2C", "2D", "2E", "2F",
    "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "3A", "3B", "3C", "3D", "3E", "3F",
    "40", "41", "42", "43", "44", "45", "46", "47", "48", "49", "4A", "4B", "4C", "4D", "4E", "4F",
    "50", "51", "52", "53", "54", "55", "56", "57", "58", "59", "5A", "5B", "5C", "5D", "5E", "5F",
    "60", "61", "62", "63", "64", "65", "66", "67", "68", "69", "6A", "6B", "6C", "6D", "6E", "6F",
    "70", "71", "72", "73", "74", "75", "76", "77", "78", "79", "7A", "7B", "7C", "7D", "7E", "7F",
    "80", "81", "82", "83", "84", "85", "86", "87", "88", "89", "8A", "8B", "8C", "8D", "8E", "8F",
    "90", "91", "92", "93", "94", "95", "96", "97", "98", "99", "9A", "9B", "9C", "9D", "9E", "9F",
    "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "AA", "AB", "AC", "AD", "AE", "AF",
    "B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "BA", "BB", "BC", "BD", "BE", "BF",
    "C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "CA", "CB", "CC", "CD", "CE", "CF",
    "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "DA", "DB", "DC", "DD", "DE", "DF",
    "E0", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "EA", "EB", "EC", "ED", "EE", "EF",
    "F0", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "FA", "FB", "FC", "FD", "FE", "FF"
]

#全局变量，记录土壤传感器的数值 默认为-1，这样就能注意到是否后续更新传感器数据的情况下，赋值成功
# 这个是传感器数值，对于湿度、温度、ph都要除以10使用
Buf_moisture = -1
Buf_temperature = -1
Buf_conductivity = -1
Buf_ph = -1
Buf_nitrogen = -1
Buf_phosphorus = -1
Buf_potassium = -1
Buf_fertility = -1
#这个是计算后的传感器数值，直接使用
moisture = -1
temperature = -1
conductivity = -1
ph = -1
nitrogen = -1
phosphorus = -1
potassium = -1
fertility = -1


###########控制部分##########
# 引脚定义
PUMP1_PIN = pins.P0    # 水泵1 - 控制水
PUMP2_PIN = pins.P1    # 水泵2 - 控制氮
PUMP3_PIN = pins.P2    # 水泵3 - 控制磷
PUMP4_PIN = pins.P8    # 水泵4 - 控制钾
PUMP5_PIN = pins.P12   # 水泵5 - 控制药


bufrev : Buffer = None

#手动逐个水泵测试
def TestPump():
    """手动测试所有水泵"""
    pins.digital_write_pin(DigitalPin.P0, 0)
    basic.pause(500)
    pins.digital_write_pin(DigitalPin.P0, 1)
    basic.pause(500)

    pins.digital_write_pin(DigitalPin.P1, 0)
    basic.pause(500)
    pins.digital_write_pin(DigitalPin.P1, 1)
    basic.pause(500)

    pins.digital_write_pin(DigitalPin.P2, 0)
    basic.pause(500)
    pins.digital_write_pin(DigitalPin.P2, 1)
    basic.pause(500)

    pins.digital_write_pin(DigitalPin.P8, 0)
    basic.pause(500)
    pins.digital_write_pin(DigitalPin.P8, 1)
    basic.pause(500)

    pins.digital_write_pin(DigitalPin.P12, 0)
    basic.pause(500)
    pins.digital_write_pin(DigitalPin.P12, 1)
    basic.pause(500)

# 接上位机
def Con323():
    global numConTo
    #serial.redirect_to_usb()
    #serial.set_baud_rate(BaudRate.BAUD_RATE9600)
    serial.redirect(SerialPin.P13, SerialPin.P14, BaudRate.BAUD_RATE9600)
    numConTo = 323

def on_logo_pressed():
    global isPumpingLong
    isPumpingLong = not (isPumpingLong)
    if isPumpingLong :
        OnAllPump()
        basic.pause(5000)
        TestPump()

    #ExecuteCMD()
#当被长按时：打开所有水泵
def on_logo_long_pressed():
    OnAllPump()

input.on_logo_event(TouchButtonEvent.LONG_PRESSED, on_logo_long_pressed)

def on_logo_released():
    OffAllPump()

input.on_logo_event(TouchButtonEvent.RELEASED, on_logo_released)


input.on_logo_event(TouchButtonEvent.PRESSED, on_logo_pressed)

def SendSoilCMD():
# 十六进制序列 01 03 00 00 00 08 44 0C 转换为十进制 1, 3, 0, 0, 0, 8, 68, 12
# 该buf2序列是用于查询485的状态。为固定。
    buf2 = bytearray(8)
    buf2.set_number(NumberFormat.UINT8_LE, 0, 0x01)
    buf2.set_number(NumberFormat.UINT8_LE, 1, 0x03)
    buf2.set_number(NumberFormat.UINT8_LE, 2, 0x00)
    buf2.set_number(NumberFormat.UINT8_LE, 3, 0x00)
    buf2.set_number(NumberFormat.UINT8_LE, 4, 0x00)
    buf2.set_number(NumberFormat.UINT8_LE, 5, 0x08)
    buf2.set_number(NumberFormat.UINT8_LE, 6, 0x44)
    buf2.set_number(NumberFormat.UINT8_LE, 7, 0x0C)
    serial.write_buffer(buf2)
    basic.pause(200)





def UpdateSoilBufferToGlobalVar(buffer: Buffer):    
    # 直接从缓冲区提取并格式化成csv供输出，并且赋值全局变量
    #全局变量，记录土壤传感器的数值 默认为-1，这样就能注意到是否后续更新传感器数据的情况下，赋值成功
    global Buf_moisture,  Buf_temperature , Buf_conductivity ,  Buf_ph , Buf_nitrogen,   Buf_phosphorus,   Buf_potassium ,   Buf_fertility 
    global moisture,  temperature , conductivity ,  ph , nitrogen,   phosphorus,   potassium ,   fertility
    # 并直接赋值到全局变量
    Buf_moisture = (buffer[3] << 8) | buffer[4]
    Buf_temperature = (buffer[5] << 8) | buffer[6]
    Buf_conductivity = (buffer[7] << 8) | buffer[8]
    Buf_ph = (buffer[9] << 8) | buffer[10]
    Buf_nitrogen = (buffer[11] << 8) | buffer[12]
    Buf_phosphorus = (buffer[13] << 8) | buffer[14]
    Buf_potassium = (buffer[15] << 8) | buffer[16]
    Buf_fertility = (buffer[17] << 8) | buffer[18]

    #计算有意义的土壤参数
    #这个是计算后的传感器数值，直接使用
    moisture = Buf_moisture / 10.0
    temperature = Buf_temperature /10.0
    conductivity = Buf_conductivity
    ph = Buf_ph / 10.0
    nitrogen = Buf_nitrogen
    phosphorus = Buf_phosphorus
    potassium = Buf_potassium
    fertility = Buf_fertility
    #以上都是更新到全局变量

def FormatSoilDataToCSV():
    # 直接把全局变量格式化为CSV，没有换行符结尾的。
    global moisture,  temperature , conductivity ,  ph , nitrogen,   phosphorus,   potassium ,   fertility
    csv_line = (str(moisture) + "," +
                str(temperature) + "," +
                str(conductivity) + "," +
                str(ph) + "," +
                str(nitrogen) + "," +
                str(phosphorus) + "," +
                str(potassium) + "," +
                str(fertility) )  
    
    return csv_line

def doIt():
    global bufrev, CMDStr
    basic.show_icon(IconNames.HAPPY)
    Con485()
    
    basic.pause(100)
    SendSoilCMD()
    
    basic.pause(200)
    bufrev = serial.read_buffer(0)
    
    basic.pause(100)
    
    
    #把这个转到323串口去
    Con323()
    basic.pause(100)
    #根据接收到的485数据，更新全局变量
    UpdateSoilBufferToGlobalVar(bufrev)
    #把全局变量输出成csv行，供串口写出发送
    s = FormatSoilDataToCSV()
    #以文本方式发送到323处。#手机还是易于处理文本，以文本方式发送为主
    serial.write_line(s)
    #以buffer方式发送到323处。
    #serial.write_buffer(bufrev)
    basic.show_icon(IconNames.YES)
    basic.show_string("S")
    basic.pause(200)
    Con323()
    basic.pause(200)
    #收323的指示
    serial.set_rx_buffer_size(80)
    basic.show_string("W")
    CMDStr = serial.read_line()
    
    basic.show_icon(IconNames.HEART)
    basic.clear_screen()
    basic.pause(200)
    basic.show_string(CMDStr)
    ExecuteCMD()
################
# def on_data_received():
#     # global CMDStr
#     # if numConTo == 323 :
#     #     CMDStr = serial.read_line()
#     #     basic.clear_screen()
#     #     basic.pause(200)
#     #     basic.show_string(CMDStr)

# serial.on_data_received(serial.delimiters(Delimiters.NEW_LINE), on_data_received)    
# AAAAAAAAAAAAAAAAAAA
def on_button_pressed_a():
    global isRunning
    isRunning = True
    while isRunning:
        init()
        doIt()
    


input.on_button_pressed(Button.A, on_button_pressed_a)



# 接485土壤传感器
def Con485():
    global numConTo
    serial.redirect(SerialPin.P15, SerialPin.P16, BaudRate.BAUD_RATE9600)
    numConTo = 485
# 另一种实现方法

def Read485andTransTo323():
    global bufrev
    Con485()
    basic.pause(100)
    SendSoilCMD()
   
    basic.pause(200)
    bufrev = serial.read_buffer(0)
    
    basic.pause(100)    
    #根据接收到的485数据，更新全局变量
    UpdateSoilBufferToGlobalVar(bufrev)
    #把全局变量输出成csv行，供串口写出发送
    s = FormatSoilDataToCSV()
    #以文本方式发送到323处。#手机还是易于处理文本，以文本方式发送为主   
    #
    basic.pause(100)
    Con323()
    serial.write_line(s)
    #basic.show_string("Y")

def on_button_pressed_b():
    global isRunning
    isRunning = False
    Read485andTransTo323()
    basic.show_string("Y")
    
def on_in_background():
        while True:
            Read485andTransTo323()
            basic.pause(2000)

control.in_background(on_in_background)


input.on_button_pressed(Button.B, on_button_pressed_b)

def bufferToHexFast(buffer: Buffer):
    result = ""
    for i in range(len(buffer)):
        result += hexTable[buffer[i]]
        if i < len(buffer) - 1:
            result += " "
    return result




######################################################## ADDON##########################

#水泵全关
def OffAllPump():
    Pump1(False)
    Pump2(False)
    Pump3(False)
    Pump4(False)
    Pump5(False)

#水泵全开
def OnAllPump():
    Pump1(True)
    Pump2(True)
    Pump3(True)
    Pump4(True)
    Pump5(True)



# 控制磷肥
def Pump3(TurnON: bool):
    if TurnON:
        pins.digital_write_pin(DigitalPin.P2, 0)
    else:
        pins.digital_write_pin(DigitalPin.P2, 1)


# 控制氮肥
def Pump2(TurnON2: bool):
    if TurnON2:
        pins.digital_write_pin(DigitalPin.P1, 0)
    else:
        pins.digital_write_pin(DigitalPin.P1, 1)

# 控制农药
def Pump5(TurnON3: bool):
    if TurnON3:
        pins.digital_write_pin(DigitalPin.P12, 0)
    else:
        pins.digital_write_pin(DigitalPin.P12, 1)
# 控制水
def Pump1(TurnON4: bool):
    if TurnON4:
        pins.digital_write_pin(DigitalPin.P0, 0)
    else:
        pins.digital_write_pin(DigitalPin.P0, 1)

# 控制钾肥
def Pump4(TurnON5: bool):
    if TurnON5:
        pins.digital_write_pin(DigitalPin.P8, 0)
    else:
        pins.digital_write_pin(DigitalPin.P8, 1)


# 执行cmdstr命令行的指令
def ExecuteCMD():
    global CMDStr, StrList, XunHuanCiShu, Shui, Dan, Lin, Jia, Yao, StrTemp, StrListIn, Shui_Condition_1, Shui_Condition_2, Dan_Condition_1, Dan_Condition_2, Lin_Condition_1, Lin_Condition_2, Jia_Condition_1, Jia_Condition_2, Yao_Condition_1, Yao_Condition_2
    OffAllPump()
    StrList = CMDStr.split(":")
    XunHuanCiShu = parse_float(StrList[0])
    Shui = parse_float(StrList[1])
    Dan = parse_float(StrList[2])
    Lin = parse_float(StrList[3])
    Jia = parse_float(StrList[4])
    Yao = parse_float(StrList[5])
    StrTemp = StrList[6]
    StrListIn = StrTemp.split(",")
    Shui_Condition_1 = StrListIn[0]
    Shui_Condition_2 = StrListIn[1]
    StrTemp = StrList[7]
    StrListIn = StrTemp.split(",")
    Dan_Condition_1 = StrListIn[0]
    Dan_Condition_2 = StrListIn[1]
    StrTemp = StrList[8]
    StrListIn = StrTemp.split(",")
    Lin_Condition_1 = StrListIn[0]
    Lin_Condition_2 = StrListIn[1]
    StrTemp = StrList[9]
    StrListIn = StrTemp.split(",")
    Jia_Condition_1 = StrListIn[0]
    Jia_Condition_2 = StrListIn[1]
    StrTemp = StrList[10]
    StrListIn = StrTemp.split(",")
    Yao_Condition_1 = StrListIn[0]
    Yao_Condition_2 = StrListIn[1]
    music.play(music.create_sound_expression(WaveShape.SQUARE,
            1600,
            1,
            255,
            0,
            200,
            SoundExpressionEffect.NONE,
            InterpolationCurve.CURVE),
        music.PlaybackMode.UNTIL_DONE)
    for index2 in range(XunHuanCiShu):
        #显示循环字样
        basic.show_leds("""
            # . # . .
            . # . . .
            # . # . #
            . . # # #
            . . # . #
            """)
        basic.pause(500)
        basic.clear_screen()
        basic.show_string("G")
        basic.pause(500)
        basic.clear_screen()
        #显示还要循环的次数
        basic.show_number(XunHuanCiShu - index2)
        basic.pause(500)
        basic.show_leds("""
            . . # . .
            . . . # .
            # # # # #
            . . . # .
            . . # . .
            """)
        basic.pause(500)    
        basic.clear_screen()

        #显示PUMP1要等待的秒数
        basic.show_number(Shui)
        basic.pause(500)
        basic.clear_screen()

        Pump1(False)
        if Shui_Condition_1 == "-" and Shui_Condition_2 == "-":
            Pump1(True)
        elif Shui_Condition_1 == "-" and Shui_Condition_2 != "-":
            if moisture < parse_float(Shui_Condition_2):
                Pump1(True)
        elif Shui_Condition_1 != "-" and Shui_Condition_2 != "-":
            if moisture > parse_float(Shui_Condition_1) and moisture < parse_float(Shui_Condition_2):
                Pump1(True)
        elif Shui_Condition_1 != "-" and Shui_Condition_2 == "-":
            if moisture > parse_float(Shui_Condition_1):
                Pump1(True)
        basic.pause(Shui * 1000)
        Pump1(False)


        #显示PUMP2要等待的秒数
        basic.show_number(Dan)
        basic.pause(500)
        basic.clear_screen()
                
        Pump2(False)
        if Dan_Condition_1 == "-" and Dan_Condition_2 == "-":
            Pump2(True)
        elif Dan_Condition_1 == "-" and Dan_Condition_2 != "-":
            if nitrogen < parse_float(Dan_Condition_2):
                Pump2(True)
        elif Dan_Condition_1 != "-" and Dan_Condition_2 != "-":
            if nitrogen > parse_float(Dan_Condition_1) and nitrogen < parse_float(Dan_Condition_2):
                Pump2(True)
        elif Dan_Condition_1 != "-" and Dan_Condition_2 == "-":
            if nitrogen > parse_float(Dan_Condition_1):
                Pump2(True)
        basic.pause(Dan * 1000)
        Pump2(False)

        #显示PUMP3要等待的秒数
        basic.show_number(Lin)
        basic.pause(500)
        basic.clear_screen()

        Pump3(False)
        if Lin_Condition_1 == "-" and Lin_Condition_2 == "-":
            Pump3(True)
        elif Lin_Condition_1 == "-" and Lin_Condition_2 != "-":
            if phosphorus < parse_float(Lin_Condition_2):
                Pump3(True)
        elif Lin_Condition_1 != "-" and Lin_Condition_2 != "-":
            if phosphorus > parse_float(Lin_Condition_1) and phosphorus < parse_float(Lin_Condition_2):
                Pump3(True)
        elif Lin_Condition_1 != "-" and Lin_Condition_2 == "-":
            if phosphorus > parse_float(Lin_Condition_1):
                Pump3(True)
        basic.pause(Lin * 1000)
        Pump3(False)
        
        #显示PUMP4要等待的秒数
        basic.show_number(Jia)
        basic.pause(500)
        basic.clear_screen()

        Pump4(False)
        if Jia_Condition_1 == "-" and Jia_Condition_2 == "-":
            Pump4(True)
        elif Jia_Condition_1 == "-" and Jia_Condition_2 != "-":
            if potassium < parse_float(Jia_Condition_2):
                Pump4(True)
        elif Jia_Condition_1 != "-" and Jia_Condition_2 != "-":
            if potassium > parse_float(Jia_Condition_1) and potassium < parse_float(Jia_Condition_2):
                Pump4(True)
        elif Jia_Condition_1 != "-" and Jia_Condition_2 == "-":
            if potassium > parse_float(Jia_Condition_1):
                Pump4(True)
        basic.pause(Jia * 1000)
        Pump4(False)

        #显示PUMP5要等待的秒数
        basic.show_number(Yao)
        basic.pause(500)
        basic.clear_screen()

        Pump5(False)
        if Yao_Condition_1 == "-" and Yao_Condition_2 == "-":
            Pump5(True)
        elif Yao_Condition_1 == "-" and Yao_Condition_2 != "-":
            Pump5(True)
        elif Yao_Condition_1 != "-" and Yao_Condition_2 != "-":
            Pump5(True)
        elif Yao_Condition_1 != "-" and Yao_Condition_2 == "-":
            Pump5(True)
        basic.pause(Yao * 1000)
        Pump5(False)
        #小循环结束
        basic.show_string("E")
        basic.pause(500)
        basic.clear_screen()
    #循环都结束了    
    basic.show_icon(IconNames.YES)
    basic.pause(500)
    music.play(music.create_sound_expression(WaveShape.SINE,
            200,
            600,
            255,
            0,
            150,
            SoundExpressionEffect.NONE,
            InterpolationCurve.LINEAR),
        music.PlaybackMode.UNTIL_DONE)
    
#初始化
def init():
    global CMDStr
    CMDStr = "2:2:1:1:1:1:-,20:-,30:-,40:-,50:-,10"
    #初始化的时候就要关掉所有泵
    OffAllPump()
    led.enable(True)
    # music.play(music.built_in_playable_melody(Melodies.POWER_UP),
    #     music.PlaybackMode.UNTIL_DONE) 不要用这种调用P0的

    music.play(music.create_sound_expression(WaveShape.NOISE,
            500,
            499,
            255,
            0,
            750,
            SoundExpressionEffect.NONE,
            InterpolationCurve.LINEAR),
        music.PlaybackMode.UNTIL_DONE)  
    #显示AI字样
    basic.show_leds("""
        . # . . #
        # . # . .
        # # # . #
        # . # . #
        # . # . #
        """)

Yao_Condition_2 = ""
Yao_Condition_1 = ""
Jia_Condition_2 = ""
Jia_Condition_1 = ""
Lin_Condition_2 = ""
Lin_Condition_1 = ""
Dan_Condition_2 = ""
Dan_Condition_1 = ""
Shui_Condition_2 = ""
Shui_Condition_1 = ""
StrListIn: List[str] = []
StrTemp = ""
Yao = 0
Jia = 0
Lin = 0
Dan = 0
Shui = 0
XunHuanCiShu = 0
StrList: List[str] = []
potassium = 0
phosphorus = 0
nitrogen = 0
moisture = 0
CMDStr = ""


#执行初始化
init()
OffAllPump()
####################################ADD ON#####################################
