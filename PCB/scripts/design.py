"""Single source of truth: parts list and the Pi-pin -> ESP32-S3 pin map."""
# Pi header pin -> (BCM number, Pi function, ESP32 GPIO)
PI = {3:(2,"SDA",8),5:(3,"SCL",9),7:(4,"",48),8:(14,"TXD",43),10:(15,"RXD",44),11:(17,"",47),12:(18,"",21),13:(27,"",18),
      15:(22,"",16),16:(23,"",17),18:(24,"",15),19:(10,"MOSI",11),21:(9,"MISO",13),22:(25,"",42),23:(11,"SCLK",12),24:(8,"CE0",10),
      26:(7,"CE1",14),27:(0,"",41),28:(1,"",40),29:(5,"",39),31:(6,"",38),32:(12,"",37),33:(13,"",36),35:(19,"",6),36:(16,"",7),
      37:(26,"",4),38:(20,"",5),40:(21,"",2)}
P5V = (2, 4); P3V3 = (1, 17); PGND = (6, 9, 14, 20, 25, 30, 34, 39)
ROBOT = {4:"breakout",5:"breakout",6:"motor PWM",13:"motor PWM",19:"motor PWM",26:"motor PWM",12:"motor PWM",16:"motor PWM",20:"motor PWM",
         21:"motor PWM",18:"SK6812 LED data",9:"servo",2:"I2C SDA",3:"I2C SCL"}
SPARE = (1, 35)
# ESP32 GPIO -> ESP32-S3-MINI-1 pad (pads 26, 28, 29 = IO26, IO33, IO34 stay unconnected)
PAD = {**{i: i + 4 for i in range(19)}, 19:23,20:24,21:25,47:27,48:30,**{35 + i: 31 + i for i in range(8)},43:39,44:40,45:41,46:44}
EN_PAD, V33_PAD, NC_PADS = 45, 3, (26, 28, 29)
def net_of_gpio(g):
    for b, f, io in PI.values():
        if io == g: return "BCM%d%s" % (b, "_" + f if f else "")
    return {19:"USB_D-_R",20:"USB_D+_R",0:"IO0",3:"LED_GRN",45:"LED_WHT",46:"LED_YEL",1:"SPARE_IO1",35:"SPARE_IO35"}[g]
# ref: (value, lib symbol, footprint, LCSC, JLC type, MPN)
def _p(*a): return a
PARTS = {
 "U1": _p("ESP32-S3-MINI-1-N8","RF_Module:ESP32-S3-MINI-1","ESP32-S3-MINI-1","C2913206","Extended","ESP32-S3-MINI-1-N8"),
 "J2": _p("USB-C (USB data)","Connector:USB_C_Receptacle_USB2.0_16P","USB_C_HRO_TYPE-C-31-M-12","C165948","Extended","TYPE-C-31-M-12"),
 "J3": _p("USB-C (PWR only)","Connector:USB_C_Receptacle_USB2.0_16P","USB_C_HRO_TYPE-C-31-M-12","C165948","Extended","TYPE-C-31-M-12"),
 "U2": _p("AMS1117-3.3","Regulator_Linear:AMS1117-3.3","SOT-223","C6186","Basic","AMS1117-3.3"),
 "D1": _p("SS54","Device:D_Schottky","D_SMA","C22452","Basic","SS54"),
 "D2": _p("SS54","Device:D_Schottky","D_SMA","C22452","Basic","SS54"),
 "SW1": _p("BOOT","Switch:SW_Push","SW_TS-1187A","C318884","Basic","TS-1187A-B-A-B"),
 "SW2": _p("RESET","Switch:SW_Push","SW_TS-1187A","C318884","Basic","TS-1187A-B-A-B"),
 "C1": _p("22uF","Device:C","C_0805","C45783","Basic","CL21A226MAQNNNE"),
 "C2": _p("22uF","Device:C","C_0805","C45783","Basic","CL21A226MAQNNNE"),
 "C3": _p("10uF","Device:C","C_0805","C15850","Basic","CL21A106KAYNNNE"),
 **{f"C{i}": _p("100nF","Device:C","C_0402","C1525","Basic","CL05B104KO5NNNC") for i in (4,5,6,7)},
 "C8": _p("1uF","Device:C","C_0402","C52923","Basic","CL05A105KA5NQNC"),
 "R1": _p("10k","Device:R","R_0402","C25744","Basic","0402WGF1002TCE"),
 "R2": _p("10k","Device:R","R_0402","C25744","Basic","0402WGF1002TCE"),
 "R3": _p("22R","Device:R","R_0402","C25092","Basic","0402WGF220JTCE"),
 "R4": _p("22R","Device:R","R_0402","C25092","Basic","0402WGF220JTCE"),
 **{f"R{i}": _p("5.1k","Device:R","R_0402","C25905","Basic","0402WGF5101TCE") for i in (5,6,7,8)},
 "R9": _p("220R","Device:R","R_0402","C25091","Basic","0402WGF2200TCE"),
 "R10": _p("470R","Device:R","R_0402","C25117","Basic","0402WGF4700TCE"),
 "R11": _p("220R","Device:R","R_0402","C25091","Basic","0402WGF2200TCE"),
 "R12": _p("470R","Device:R","R_0402","C25117","Basic","0402WGF4700TCE"),
 "R13": _p("2.2k","Device:R","R_0402","C25879","Basic","0402WGF2201TCE"),
 "R14": _p("2.2k","Device:R","R_0603","C4190","Basic","0603WAF2201T5E"),     # 0603 so that IO8 can pass between its pads
 "D3": _p("WHITE","Device:LED","LED_0603","C2290","Basic","KT-0603W"),
 "D4": _p("YELLOW","Device:LED","LED_0805","C2296","Basic","KT-0805Y"),
 "D5": _p("GREEN","Device:LED","LED_0805","C2297","Basic","KT-0805G"),
 "D6": _p("RED (PWR)","Device:LED","LED_0603","C2286","Basic","KT-0603R"),
}
NOBOM = {
 "J1": ("2x20 header (kit part)","Connector_Generic:Conn_02x20_Odd_Even","PiHeader_2x20"),
 **{f"H{i}": ("M2.5","Mechanical:MountingHole_Pad","MountingHole_2.75_GND") for i in (1,2,3,4)},
 **{f"TP{i+1}": (n,"Connector:TestPoint","TestPad_1.2mm") for i, n in enumerate(("5V","3V3","GND","EN","IO0","TX","RX","IO1","IO35"))},
}
