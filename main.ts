// 是否循环运行 
let isRunning = false
// 是否在长泵水
let isPumpingLong = false
// 记录现在连接到了哪一个串口？正在处理的串口，所有的输入输出都是在这个串口上。
let numConTo = 0
//  预定义HEX字符查找表
let hexTable = ["00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "0A", "0B", "0C", "0D", "0E", "0F", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "1A", "1B", "1C", "1D", "1E", "1F", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "2A", "2B", "2C", "2D", "2E", "2F", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "3A", "3B", "3C", "3D", "3E", "3F", "40", "41", "42", "43", "44", "45", "46", "47", "48", "49", "4A", "4B", "4C", "4D", "4E", "4F", "50", "51", "52", "53", "54", "55", "56", "57", "58", "59", "5A", "5B", "5C", "5D", "5E", "5F", "60", "61", "62", "63", "64", "65", "66", "67", "68", "69", "6A", "6B", "6C", "6D", "6E", "6F", "70", "71", "72", "73", "74", "75", "76", "77", "78", "79", "7A", "7B", "7C", "7D", "7E", "7F", "80", "81", "82", "83", "84", "85", "86", "87", "88", "89", "8A", "8B", "8C", "8D", "8E", "8F", "90", "91", "92", "93", "94", "95", "96", "97", "98", "99", "9A", "9B", "9C", "9D", "9E", "9F", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "AA", "AB", "AC", "AD", "AE", "AF", "B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "BA", "BB", "BC", "BD", "BE", "BF", "C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "CA", "CB", "CC", "CD", "CE", "CF", "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "DA", "DB", "DC", "DD", "DE", "DF", "E0", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "EA", "EB", "EC", "ED", "EE", "EF", "F0", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "FA", "FB", "FC", "FD", "FE", "FF"]
// 全局变量，记录土壤传感器的数值 默认为-1，这样就能注意到是否后续更新传感器数据的情况下，赋值成功
//  这个是传感器数值，对于湿度、温度、ph都要除以10使用
let Buf_moisture = -1
let Buf_temperature = -1
let Buf_conductivity = -1
let Buf_ph = -1
let Buf_nitrogen = -1
let Buf_phosphorus = -1
let Buf_potassium = -1
let Buf_fertility = -1
// 这个是计算后的传感器数值，直接使用
let moisture = -1
let temperature = -1
let conductivity = -1
let ph = -1
let nitrogen = -1
let phosphorus = -1
let potassium = -1
let fertility = -1
// ##########控制部分##########
//  引脚定义
let PUMP1_PIN = pins.P0
//  水泵1 - 控制水
let PUMP2_PIN = pins.P1
//  水泵2 - 控制氮
let PUMP3_PIN = pins.P2
//  水泵3 - 控制磷
let PUMP4_PIN = pins.P8
//  水泵4 - 控制钾
let PUMP5_PIN = pins.P12
//  水泵5 - 控制药
let bufrev : Buffer = null
// 手动逐个水泵测试
function TestPump() {
    /** 手动测试所有水泵 */
    pins.digitalWritePin(DigitalPin.P0, 0)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P0, 1)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P1, 0)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P1, 1)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P2, 0)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P2, 1)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P8, 0)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P8, 1)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P12, 0)
    basic.pause(500)
    pins.digitalWritePin(DigitalPin.P12, 1)
    basic.pause(500)
}

//  接上位机
function Con323() {
    
    // serial.redirect_to_usb()
    // serial.set_baud_rate(BaudRate.BAUD_RATE9600)
    serial.redirect(SerialPin.P13, SerialPin.P14, BaudRate.BaudRate9600)
    numConTo = 323
}

// ExecuteCMD()
// 当被长按时：打开所有水泵
input.onLogoEvent(TouchButtonEvent.LongPressed, function on_logo_long_pressed() {
    OnAllPump()
})
input.onLogoEvent(TouchButtonEvent.Released, function on_logo_released() {
    OffAllPump()
})
input.onLogoEvent(TouchButtonEvent.Pressed, function on_logo_pressed() {
    
    isPumpingLong = !isPumpingLong
    if (isPumpingLong) {
        OnAllPump()
        basic.pause(5000)
        TestPump()
    }
    
})
function SendSoilCMD() {
    //  十六进制序列 01 03 00 00 00 08 44 0C 转换为十进制 1, 3, 0, 0, 0, 8, 68, 12
    //  该buf2序列是用于查询485的状态。为固定。
    let buf2 = control.createBuffer(8)
    buf2.setNumber(NumberFormat.UInt8LE, 0, 0x01)
    buf2.setNumber(NumberFormat.UInt8LE, 1, 0x03)
    buf2.setNumber(NumberFormat.UInt8LE, 2, 0x00)
    buf2.setNumber(NumberFormat.UInt8LE, 3, 0x00)
    buf2.setNumber(NumberFormat.UInt8LE, 4, 0x00)
    buf2.setNumber(NumberFormat.UInt8LE, 5, 0x08)
    buf2.setNumber(NumberFormat.UInt8LE, 6, 0x44)
    buf2.setNumber(NumberFormat.UInt8LE, 7, 0x0C)
    serial.writeBuffer(buf2)
    basic.pause(200)
}

function UpdateSoilBufferToGlobalVar(buffer: Buffer) {
    //  直接从缓冲区提取并格式化成csv供输出，并且赋值全局变量
    // 全局变量，记录土壤传感器的数值 默认为-1，这样就能注意到是否后续更新传感器数据的情况下，赋值成功
    
    
    //  并直接赋值到全局变量
    Buf_moisture = buffer[3] << 8 | buffer[4]
    Buf_temperature = buffer[5] << 8 | buffer[6]
    Buf_conductivity = buffer[7] << 8 | buffer[8]
    Buf_ph = buffer[9] << 8 | buffer[10]
    Buf_nitrogen = buffer[11] << 8 | buffer[12]
    Buf_phosphorus = buffer[13] << 8 | buffer[14]
    Buf_potassium = buffer[15] << 8 | buffer[16]
    Buf_fertility = buffer[17] << 8 | buffer[18]
    // 计算有意义的土壤参数
    // 这个是计算后的传感器数值，直接使用
    moisture = Buf_moisture / 10.0
    temperature = Buf_temperature / 10.0
    conductivity = Buf_conductivity
    ph = Buf_ph / 10.0
    nitrogen = Buf_nitrogen
    phosphorus = Buf_phosphorus
    potassium = Buf_potassium
    fertility = Buf_fertility
}

// 以上都是更新到全局变量
function FormatSoilDataToCSV(): string {
    //  直接把全局变量格式化为CSV，没有换行符结尾的。
    
    let csv_line = "" + moisture + "," + ("" + temperature) + "," + ("" + conductivity) + "," + ("" + ph) + "," + ("" + nitrogen) + "," + ("" + phosphorus) + "," + ("" + potassium) + "," + ("" + fertility)
    return csv_line
}

function doIt() {
    
    basic.showIcon(IconNames.Happy)
    Con485()
    basic.pause(100)
    SendSoilCMD()
    basic.pause(200)
    bufrev = serial.readBuffer(0)
    basic.pause(100)
    // 把这个转到323串口去
    Con323()
    basic.pause(100)
    // 根据接收到的485数据，更新全局变量
    UpdateSoilBufferToGlobalVar(bufrev)
    // 把全局变量输出成csv行，供串口写出发送
    let s = FormatSoilDataToCSV()
    // 以文本方式发送到323处。#手机还是易于处理文本，以文本方式发送为主
    serial.writeLine(s)
    // 以buffer方式发送到323处。
    // serial.write_buffer(bufrev)
    basic.showIcon(IconNames.Yes)
    basic.showString("S")
    basic.pause(200)
    Con323()
    basic.pause(200)
    // 收323的指示
    serial.setRxBufferSize(80)
    basic.showString("W")
    CMDStr = serial.readLine()
    basic.showIcon(IconNames.Heart)
    basic.clearScreen()
    basic.pause(200)
    basic.showString(CMDStr)
    ExecuteCMD()
}

// ###############
//  def on_data_received():
//      # global CMDStr
//      # if numConTo == 323 :
//      #     CMDStr = serial.read_line()
//      #     basic.clear_screen()
//      #     basic.pause(200)
//      #     basic.show_string(CMDStr)
//  serial.on_data_received(serial.delimiters(Delimiters.NEW_LINE), on_data_received)    
//  AAAAAAAAAAAAAAAAAAA
input.onButtonPressed(Button.A, function on_button_pressed_a() {
    
    isRunning = true
    while (isRunning) {
        init()
        doIt()
    }
})
//  接485土壤传感器
function Con485() {
    
    serial.redirect(SerialPin.P15, SerialPin.P16, BaudRate.BaudRate9600)
    numConTo = 485
}

//  另一种实现方法
function Read485andTransTo323() {
    
    Con485()
    basic.pause(100)
    SendSoilCMD()
    basic.pause(200)
    bufrev = serial.readBuffer(0)
    basic.pause(100)
    // 根据接收到的485数据，更新全局变量
    UpdateSoilBufferToGlobalVar(bufrev)
    // 把全局变量输出成csv行，供串口写出发送
    let s = FormatSoilDataToCSV()
    // 以文本方式发送到323处。#手机还是易于处理文本，以文本方式发送为主   
    // 
    basic.pause(100)
    Con323()
    serial.writeLine(s)
}

// basic.show_string("Y")
control.inBackground(function on_in_background() {
    while (true) {
        Read485andTransTo323()
        basic.pause(2000)
    }
})
input.onButtonPressed(Button.B, function on_button_pressed_b() {
    
    isRunning = false
    Read485andTransTo323()
    basic.showString("Y")
})
function bufferToHexFast(buffer: Buffer): string {
    let result = ""
    for (let i = 0; i < buffer.length; i++) {
        result += hexTable[buffer[i]]
        if (i < buffer.length - 1) {
            result += " "
        }
        
    }
    return result
}

// ####################################################### ADDON##########################
// 水泵全关
function OffAllPump() {
    Pump1(false)
    Pump2(false)
    Pump3(false)
    Pump4(false)
    Pump5(false)
}

// 水泵全开
function OnAllPump() {
    Pump1(true)
    Pump2(true)
    Pump3(true)
    Pump4(true)
    Pump5(true)
}

//  控制磷肥
function Pump3(TurnON: boolean) {
    if (TurnON) {
        pins.digitalWritePin(DigitalPin.P2, 0)
    } else {
        pins.digitalWritePin(DigitalPin.P2, 1)
    }
    
}

//  控制氮肥
function Pump2(TurnON2: boolean) {
    if (TurnON2) {
        pins.digitalWritePin(DigitalPin.P1, 0)
    } else {
        pins.digitalWritePin(DigitalPin.P1, 1)
    }
    
}

//  控制农药
function Pump5(TurnON3: boolean) {
    if (TurnON3) {
        pins.digitalWritePin(DigitalPin.P12, 0)
    } else {
        pins.digitalWritePin(DigitalPin.P12, 1)
    }
    
}

//  控制水
function Pump1(TurnON4: boolean) {
    if (TurnON4) {
        pins.digitalWritePin(DigitalPin.P0, 0)
    } else {
        pins.digitalWritePin(DigitalPin.P0, 1)
    }
    
}

//  控制钾肥
function Pump4(TurnON5: boolean) {
    if (TurnON5) {
        pins.digitalWritePin(DigitalPin.P8, 0)
    } else {
        pins.digitalWritePin(DigitalPin.P8, 1)
    }
    
}

//  执行cmdstr命令行的指令
function ExecuteCMD() {
    
    OffAllPump()
    StrList = _py.py_string_split(CMDStr, ":")
    XunHuanCiShu = parseFloat(StrList[0])
    Shui = parseFloat(StrList[1])
    Dan = parseFloat(StrList[2])
    Lin = parseFloat(StrList[3])
    Jia = parseFloat(StrList[4])
    Yao = parseFloat(StrList[5])
    StrTemp = StrList[6]
    StrListIn = _py.py_string_split(StrTemp, ",")
    Shui_Condition_1 = StrListIn[0]
    Shui_Condition_2 = StrListIn[1]
    StrTemp = StrList[7]
    StrListIn = _py.py_string_split(StrTemp, ",")
    Dan_Condition_1 = StrListIn[0]
    Dan_Condition_2 = StrListIn[1]
    StrTemp = StrList[8]
    StrListIn = _py.py_string_split(StrTemp, ",")
    Lin_Condition_1 = StrListIn[0]
    Lin_Condition_2 = StrListIn[1]
    StrTemp = StrList[9]
    StrListIn = _py.py_string_split(StrTemp, ",")
    Jia_Condition_1 = StrListIn[0]
    Jia_Condition_2 = StrListIn[1]
    StrTemp = StrList[10]
    StrListIn = _py.py_string_split(StrTemp, ",")
    Yao_Condition_1 = StrListIn[0]
    Yao_Condition_2 = StrListIn[1]
    music.play(music.createSoundExpression(WaveShape.Square, 1600, 1, 255, 0, 200, SoundExpressionEffect.None, InterpolationCurve.Curve), music.PlaybackMode.UntilDone)
    for (let index2 = 0; index2 < XunHuanCiShu; index2++) {
        // 显示循环字样
        basic.showLeds(`
            # . # . .
            . # . . .
            # . # . #
            . . # # #
            . . # . #
            `)
        basic.pause(500)
        basic.clearScreen()
        basic.showString("G")
        basic.pause(500)
        basic.clearScreen()
        // 显示还要循环的次数
        basic.showNumber(XunHuanCiShu - index2)
        basic.pause(500)
        basic.showLeds(`
            . . # . .
            . . . # .
            # # # # #
            . . . # .
            . . # . .
            `)
        basic.pause(500)
        basic.clearScreen()
        // 显示PUMP1要等待的秒数
        basic.showNumber(Shui)
        basic.pause(500)
        basic.clearScreen()
        Pump1(false)
        if (Shui_Condition_1 == "-" && Shui_Condition_2 == "-") {
            Pump1(true)
        } else if (Shui_Condition_1 == "-" && Shui_Condition_2 != "-") {
            if (moisture < parseFloat(Shui_Condition_2)) {
                Pump1(true)
            }
            
        } else if (Shui_Condition_1 != "-" && Shui_Condition_2 != "-") {
            if (moisture > parseFloat(Shui_Condition_1) && moisture < parseFloat(Shui_Condition_2)) {
                Pump1(true)
            }
            
        } else if (Shui_Condition_1 != "-" && Shui_Condition_2 == "-") {
            if (moisture > parseFloat(Shui_Condition_1)) {
                Pump1(true)
            }
            
        }
        
        basic.pause(Shui * 1000)
        Pump1(false)
        // 显示PUMP2要等待的秒数
        basic.showNumber(Dan)
        basic.pause(500)
        basic.clearScreen()
        Pump2(false)
        if (Dan_Condition_1 == "-" && Dan_Condition_2 == "-") {
            Pump2(true)
        } else if (Dan_Condition_1 == "-" && Dan_Condition_2 != "-") {
            if (nitrogen < parseFloat(Dan_Condition_2)) {
                Pump2(true)
            }
            
        } else if (Dan_Condition_1 != "-" && Dan_Condition_2 != "-") {
            if (nitrogen > parseFloat(Dan_Condition_1) && nitrogen < parseFloat(Dan_Condition_2)) {
                Pump2(true)
            }
            
        } else if (Dan_Condition_1 != "-" && Dan_Condition_2 == "-") {
            if (nitrogen > parseFloat(Dan_Condition_1)) {
                Pump2(true)
            }
            
        }
        
        basic.pause(Dan * 1000)
        Pump2(false)
        // 显示PUMP3要等待的秒数
        basic.showNumber(Lin)
        basic.pause(500)
        basic.clearScreen()
        Pump3(false)
        if (Lin_Condition_1 == "-" && Lin_Condition_2 == "-") {
            Pump3(true)
        } else if (Lin_Condition_1 == "-" && Lin_Condition_2 != "-") {
            if (phosphorus < parseFloat(Lin_Condition_2)) {
                Pump3(true)
            }
            
        } else if (Lin_Condition_1 != "-" && Lin_Condition_2 != "-") {
            if (phosphorus > parseFloat(Lin_Condition_1) && phosphorus < parseFloat(Lin_Condition_2)) {
                Pump3(true)
            }
            
        } else if (Lin_Condition_1 != "-" && Lin_Condition_2 == "-") {
            if (phosphorus > parseFloat(Lin_Condition_1)) {
                Pump3(true)
            }
            
        }
        
        basic.pause(Lin * 1000)
        Pump3(false)
        // 显示PUMP4要等待的秒数
        basic.showNumber(Jia)
        basic.pause(500)
        basic.clearScreen()
        Pump4(false)
        if (Jia_Condition_1 == "-" && Jia_Condition_2 == "-") {
            Pump4(true)
        } else if (Jia_Condition_1 == "-" && Jia_Condition_2 != "-") {
            if (potassium < parseFloat(Jia_Condition_2)) {
                Pump4(true)
            }
            
        } else if (Jia_Condition_1 != "-" && Jia_Condition_2 != "-") {
            if (potassium > parseFloat(Jia_Condition_1) && potassium < parseFloat(Jia_Condition_2)) {
                Pump4(true)
            }
            
        } else if (Jia_Condition_1 != "-" && Jia_Condition_2 == "-") {
            if (potassium > parseFloat(Jia_Condition_1)) {
                Pump4(true)
            }
            
        }
        
        basic.pause(Jia * 1000)
        Pump4(false)
        // 显示PUMP5要等待的秒数
        basic.showNumber(Yao)
        basic.pause(500)
        basic.clearScreen()
        Pump5(false)
        if (Yao_Condition_1 == "-" && Yao_Condition_2 == "-") {
            Pump5(true)
        } else if (Yao_Condition_1 == "-" && Yao_Condition_2 != "-") {
            Pump5(true)
        } else if (Yao_Condition_1 != "-" && Yao_Condition_2 != "-") {
            Pump5(true)
        } else if (Yao_Condition_1 != "-" && Yao_Condition_2 == "-") {
            Pump5(true)
        }
        
        basic.pause(Yao * 1000)
        Pump5(false)
        // 小循环结束
        basic.showString("E")
        basic.pause(500)
        basic.clearScreen()
    }
    // 循环都结束了    
    basic.showIcon(IconNames.Yes)
    basic.pause(500)
    music.play(music.createSoundExpression(WaveShape.Sine, 200, 600, 255, 0, 150, SoundExpressionEffect.None, InterpolationCurve.Linear), music.PlaybackMode.UntilDone)
}

// 初始化
function init() {
    
    CMDStr = "2:2:1:1:1:1:-,20:-,30:-,40:-,50:-,10"
    // 初始化的时候就要关掉所有泵
    OffAllPump()
    led.enable(true)
    //  music.play(music.built_in_playable_melody(Melodies.POWER_UP),
    //      music.PlaybackMode.UNTIL_DONE) 不要用这种调用P0的
    music.play(music.createSoundExpression(WaveShape.Noise, 500, 499, 255, 0, 750, SoundExpressionEffect.None, InterpolationCurve.Linear), music.PlaybackMode.UntilDone)
    // 显示AI字样
    basic.showLeds(`
        . # . . #
        # . # . .
        # # # . #
        # . # . #
        # . # . #
        `)
}

let Yao_Condition_2 = ""
let Yao_Condition_1 = ""
let Jia_Condition_2 = ""
let Jia_Condition_1 = ""
let Lin_Condition_2 = ""
let Lin_Condition_1 = ""
let Dan_Condition_2 = ""
let Dan_Condition_1 = ""
let Shui_Condition_2 = ""
let Shui_Condition_1 = ""
let StrListIn : string[] = []
let StrTemp = ""
let Yao = 0
let Jia = 0
let Lin = 0
let Dan = 0
let Shui = 0
let XunHuanCiShu = 0
let StrList : string[] = []
potassium = 0
phosphorus = 0
nitrogen = 0
moisture = 0
let CMDStr = ""
// 执行初始化
init()
OffAllPump()
