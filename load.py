import json
import socket
import time
import threading
import ctypes
import sys
import random
import textwrap

ACTIVE_SCAN_THREAD = 0
SUMMARY_VISIBLE = False
CURRENT_FOCUS = 0

# Caches bodies in the current system for cross-referencing parent / sibling stats
SYSTEM_BODIES = {}
SYSTEM_SUMMARY = []

ASTRO_DATA = {
    "ammonia world": {"meanMass": 6.2799, "stdMass": 19.8256, "meanGrav": 1.2952, "stdGrav": 1.8376, "meanTilt": -0.0044, "stdTilt": 0.895, "meanEcc": 0.0382, "stdEcc": 0.0821, "meanInc": -0.0299, "stdInc": 17.0794, "meanOrbPer": 1967.3645, "stdOrbPer": 4799.2827, "meanRad": 8408.8509, "stdRad": 9898.005, "meanRotPer": 25.5202, "stdRotPer": 64.212, "meanPress": 1580.6746, "stdPress": 14923.1568, "meanTemp": 205.9566, "stdTemp": 209.6219},
    "ammonia world moon": {"meanMass": 0.4171, "stdMass": 0.9305, "meanGrav": 0.5155, "stdGrav": 0.5353, "meanTilt": -0.0098, "stdTilt": 0.5041, "meanEcc": 0.0018, "stdEcc": 0.0115, "meanInc": 0.2064, "stdInc": 46.6234, "meanOrbPer": 176.6825, "stdOrbPer": 249.9666, "meanRad": 5055.8395, "stdRad": 5425.5883, "meanRotPer": 44.1738, "stdRotPer": 70.5579, "meanPress": 32.184, "stdPress": 187.8536, "meanTemp": 210.0205, "stdTemp": 212.5352},
    "sudarsky class i gas giant": {"meanMass": 115.8705, "stdMass": 179.9272, "meanGrav": 1.3946, "stdGrav": 1.6487, "meanTilt": -0.004, "stdTilt": 0.9595, "meanEcc": 0.0577, "stdEcc": 0.1346, "meanInc": -0.0809, "stdInc": 32.4585, "meanOrbPer": 8528.4827, "stdOrbPer": 175116.5171, "meanRad": 48188.4493, "stdRad": 51531.9972, "meanRotPer": 27.7785, "stdRotPer": 1754.2052, "meanTemp": 85.4838, "stdTemp": 91.8753},
    "sudarsky class i gas giant moon": {"meanMass": 58.2848, "stdMass": 111.7867, "meanGrav": 0.7864, "stdGrav": 1.0013, "meanTilt": -0.0037, "stdTilt": 0.6637, "meanEcc": 0.0079, "stdEcc": 0.0238, "meanInc": -0.2176, "stdInc": 36.8533, "meanOrbPer": 225.0037, "stdOrbPer": 320.9527, "meanRad": 38442.7324, "stdRad": 43678.7622, "meanRotPer": 78.8256, "stdRotPer": 137.8978, "meanTemp": 78.8198, "stdTemp": 87.2723},
    "sudarsky class ii gas giant": {"meanMass": 437.1542, "stdMass": 529.9349, "meanGrav": 3.3419, "stdGrav": 3.8282, "meanTilt": -0.0026, "stdTilt": 1.1301, "meanEcc": 0.0607, "stdEcc": 0.1288, "meanInc": -0.0911, "stdInc": 29.0535, "meanOrbPer": 3748.6491, "stdOrbPer": 34216.4187, "meanRad": 65302.79, "stdRad": 67598.2959, "meanRotPer": 30.7101, "stdRotPer": 250.2526, "meanTemp": 191.4202, "stdTemp": 193.4979},
    "sudarsky class ii gas giant moon": {"meanMass": 231.3385, "stdMass": 352.8477, "meanGrav": 1.8459, "stdGrav": 2.4991, "meanTilt": -0.0072, "stdTilt": 0.5098, "meanEcc": 0.0038, "stdEcc": 0.0191, "meanInc": -0.5723, "stdInc": 47.3439, "meanOrbPer": 179.7717, "stdOrbPer": 236.3807, "meanRad": 56192.9261, "stdRad": 59601.2218, "meanRotPer": 90.1582, "stdRotPer": 127.0114, "meanTemp": 195.3373, "stdTemp": 197.2328},
    "sudarsky class iii gas giant": {"meanMass": 1260.007, "stdMass": 1460.602, "meanGrav": 9.5382, "stdGrav": 11.262, "meanTilt": -0.0029, "stdTilt": 1.3469, "meanEcc": 0.0576, "stdEcc": 0.1093, "meanInc": -0.05, "stdInc": 23.1879, "meanOrbPer": 1835.3788, "stdOrbPer": 37865.5656, "meanRad": 70683.5782, "stdRad": 71781.6179, "meanRotPer": 16.7108, "stdRotPer": 131.4666, "meanTemp": 436.8231, "stdTemp": 461.1805},
    "sudarsky class iii gas giant moon": {"meanMass": 841.5025, "stdMass": 1114.716, "meanGrav": 6.1729, "stdGrav": 8.3075, "meanTilt": -0.0062, "stdTilt": 0.5106, "meanEcc": 0.0026, "stdEcc": 0.0161, "meanInc": -0.0561, "stdInc": 49.8113, "meanOrbPer": 174.8406, "stdOrbPer": 216.6323, "meanRad": 68662.5741, "stdRad": 70043.109, "meanRotPer": 45.9702, "stdRotPer": 77.7176, "meanTemp": 480.3896, "stdTemp": 504.3025},
    "sudarsky class iv gas giant": {"meanMass": 2473.578, "stdMass": 2734.1953, "meanGrav": 22.0518, "stdGrav": 24.8398, "meanTilt": -0.0031, "stdTilt": 1.4804, "meanEcc": 0.0613, "stdEcc": 0.1099, "meanInc": 0.0211, "stdInc": 26.5141, "meanOrbPer": 1368.7197, "stdOrbPer": 53569.6479, "meanRad": 67671.6315, "stdRad": 68082.0791, "meanRotPer": 14.5466, "stdRotPer": 7880.1319, "meanTemp": 974.8826, "stdTemp": 984.7873},
    "sudarsky class iv gas giant moon": {"meanMass": 1853.365, "stdMass": 2109.281, "meanGrav": 14.8052, "stdGrav": 17.4762, "meanTilt": -0.0003, "stdTilt": 0.3425, "meanEcc": 0.0003, "stdEcc": 0.0053, "meanInc": -0.237, "stdInc": 51.6791, "meanOrbPer": 149.6828, "stdOrbPer": 182.2013, "meanRad": 71688.5742, "stdRad": 72017.2994, "meanRotPer": 19.7415, "stdRotPer": 41.0575, "meanTemp": 1040.4279, "stdTemp": 1054.0048},
    "sudarsky class v gas giant": {"meanMass": 1571.8738, "stdMass": 2012.7049, "meanGrav": 13.5798, "stdGrav": 17.8753, "meanTilt": -0.0085, "stdTilt": 1.1255, "meanEcc": 0.0953, "stdEcc": 0.168, "meanInc": 0.0211, "stdInc": 26.5141, "meanOrbPer": 1368.7197, "stdOrbPer": 53569.6479, "meanRad": 67671.6315, "stdRad": 68082.0791, "meanRotPer": 14.5466, "stdRotPer": 7880.1319, "meanTemp": 974.8826, "stdTemp": 984.7873},
    "sudarsky class v gas giant moon": {"meanMass": 2308.4007, "stdMass": 2485.0093, "meanGrav": 19.0039, "stdGrav": 21.0119, "meanTilt": -0.0057, "stdTilt": 0.3317, "meanEcc": 0.0002, "stdEcc": 0.0031, "meanInc": -0.2165, "stdInc": 51.7776, "meanOrbPer": 113.2923, "stdOrbPer": 139.7092, "meanRad": 71168.3655, "stdRad": 71323.46, "meanRotPer": 8.8437, "stdRotPer": 19.6306, "meanTemp": 1806.7491, "stdTemp": 1834.8007},
    "gas giant with ammonia based life": {"meanMass": 190.2558, "stdMass": 258.9913, "meanGrav": 1.8321, "stdGrav": 2.1337, "meanTilt": -0.0035, "stdTilt": 1.0232, "meanEcc": 0.0515, "stdEcc": 0.1128, "meanInc": -0.055, "stdInc": 25.5947, "meanOrbPer": 4378.0676, "stdOrbPer": 20239.4189, "meanRad": 55916.2081, "stdRad": 58780.5947, "meanRotPer": 33.6383, "stdRotPer": 227.0906, "meanTemp": 123.1404, "stdTemp": 123.971},
    "gas giant with ammonia based life moon": {"meanMass": 72.3282, "stdMass": 144.5461, "meanGrav": 0.8669, "stdGrav": 1.1786, "meanTilt": -0.0105, "stdTilt": 0.5016, "meanEcc": 0.0045, "stdEcc": 0.0176, "meanInc": -0.2114, "stdInc": 41.5119, "meanOrbPer": 226.5766, "stdOrbPer": 316.3392, "meanRad": 39931.5704, "stdRad": 44847.1215, "meanRotPer": 84.3883, "stdRotPer": 139.9468, "meanTemp": 122.3227, "stdTemp": 123.1205},
    "gas giant with water based life": {"meanMass": 436.5993, "stdMass": 529.5753, "meanGrav": 3.3403, "stdGrav": 3.8278, "meanTilt": -0.0038, "stdTilt": 1.131, "meanEcc": 0.0608, "stdEcc": 0.1287, "meanInc": -0.0794, "stdInc": 29.1074, "meanOrbPer": 3726.9786, "stdOrbPer": 20797.5588, "meanRad": 65246.2044, "stdRad": 67552.4298, "meanRotPer": 33.6383, "stdRotPer": 227.0906, "meanTemp": 191.4404, "stdTemp": 193.533},
    "gas giant with water based life moon": {"meanMass": 240.3468, "stdMass": 354.8281, "meanGrav": 1.9044, "stdGrav": 2.5194, "meanTilt": -0.0036, "stdTilt": 0.4908, "meanEcc": 0.0032, "stdEcc": 0.0168, "meanInc": -0.5618, "stdInc": 47.8771, "meanOrbPer": 192.2732, "stdOrbPer": 250.3337, "meanRad": 57525.3956, "stdRad": 60731.6515, "meanRotPer": 89.3558, "stdRotPer": 126.7267, "meanTemp": 195.5653, "stdTemp": 197.574},
    "helium gas giant": {"meanMass": 1994.57, "stdMass": 2551.7185, "meanGrav": 97.6613, "stdGrav": 162.9335, "meanTilt": -0.134, "stdTilt": 0.3069, "meanEcc": 0.0204, "stdEcc": 0.0485, "meanInc": -0.2744, "stdInc": 5, "meanOrbPer": 3619.2371, "stdOrbPer": 5448.9139, "meanRad": 28893.6359, "stdRad": 29927.0512, "meanRotPer": 11.6048, "stdRotPer": 23.038, "meanTemp": 724.5317, "stdTemp": 895.152},
    "helium gas giant moon": {"meanMass": 1280.3706, "stdMass": 1542.7959, "meanGrav": 10.1766, "stdGrav": 12.3838, "meanTilt": 0.1318, "stdTilt": 0.3286, "meanEcc": 0, "stdEcc": 0, "meanInc": 18.8866, "stdInc": 57.6393, "meanOrbPer": 125.8333, "stdOrbPer": 141.7716, "meanRad": 71183.765, "stdRad": 71294.8918, "meanRotPer": 34.3574, "stdRotPer": 54.817, "meanTemp": 634.3137, "stdTemp": 662.842},
    "helium rich gas giant": {"meanMass": 1073.0771, "stdMass": 1562.2543, "meanGrav": 9.9668, "stdGrav": 15.0316, "meanTilt": -0.0031, "stdTilt": 1.3967, "meanEcc": 0.0538, "stdEcc": 0.0935, "meanInc": -0.0447, "stdInc": 17.6016, "meanOrbPer": 2529.9569, "stdOrbPer": 16440.1522, "meanRad": 60682.4736, "stdRad": 62769.5914, "meanRotPer": 19.0403, "stdRotPer": 177.127, "meanTemp": 428.5031, "stdTemp": 555.321},
    "helium rich gas giant moon": {"meanMass": 480.5887, "stdMass": 732.8413, "meanGrav": 3.6206, "stdGrav": 5.6093, "meanTilt": -0.0033, "stdTilt": 0.3447, "meanEcc": 0.0004, "stdEcc": 0.0052, "meanInc": -0.1179, "stdInc": 51.2562, "meanOrbPer": 234.9243, "stdOrbPer": 308.3231, "meanRad": 64906.2755, "stdRad": 67102.6584, "meanRotPer": 66.2095, "stdRotPer": 109.0796, "meanTemp": 362.407, "stdTemp": 504.2437},
    "earthlike body": {"meanMass": 0.8005, "stdMass": 0.9907, "meanGrav": 0.955, "stdGrav": 0.9923, "meanTilt": -0.0051, "stdTilt": 0.935, "meanEcc": 0.0237, "stdEcc": 0.0582, "meanInc": -0.0423, "stdInc": 11.4364, "meanOrbPer": 846.0562, "stdOrbPer": 2036.9016, "meanRad": 5401.6437, "stdRad": 5518.5969, "meanRotPer": 28.108, "stdRotPer": 62.8037, "meanPress": 1.1517, "stdPress": 1.5095, "meanTemp": 285.2065, "stdTemp": 285.7456},
    "earthlike body moon": {"meanMass": 0.4069, "stdMass": 0.4796, "meanGrav": 0.6596, "stdGrav": 0.6741, "meanTilt": -0.0056, "stdTilt": 0.4734, "meanEcc": 0.0014, "stdEcc": 0.0103, "meanInc": -0.6278, "stdInc": 47.3059, "meanOrbPer": 102.1246, "stdOrbPer": 194.4529, "meanRad": 4881.0366, "stdRad": 4942.7294, "meanRotPer": 40.7001, "stdRotPer": 55.3716, "meanPress": 0.7995, "stdPress": 0.951, "meanTemp": 281.1657, "stdTemp": 281.6189},
    "high metal content body": {"meanMass": 1.0475, "stdMass": 2.9096, "meanGrav": 0.8064, "stdGrav": 1.0675, "meanTilt": -0.0043, "stdTilt": 0.8648, "meanEcc": 0.0271, "stdEcc": 0.0759, "meanInc": -0.031, "stdInc": 17.5778, "meanOrbPer": 1332.3433, "stdOrbPer": 32409.3893, "meanRad": 4334.9637, "stdRad": 5128.2822, "meanRotPer": 20.6322, "stdRotPer": 61.1736, "meanPress": 63325.9776, "stdPress": 5641524.064, "meanTemp": 625.9059, "stdTemp": 1035.1896},
    "high metal content body moon": {"meanMass": 0.1408, "stdMass": 0.4348, "meanGrav": 0.376, "stdGrav": 0.4611, "meanTilt": -0.005, "stdTilt": 0.8864, "meanEcc": 0.0124, "stdEcc": 0.0359, "meanInc": 0.0025, "stdInc": 2.7461, "meanOrbPer": 5.0572, "stdOrbPer": 8.7837, "meanRad": 2425.82, "stdRad": 2817.9575, "meanRotPer": 5.1381, "stdRotPer": 8.6649, "meanPress": 795.8505, "stdPress": 85228.672, "meanTemp": 297.9797, "stdTemp": 406.2542},
    "icy body": {"meanMass": 1.7551, "stdMass": 6.1605, "meanGrav": 0.6271, "stdGrav": 0.8448, "meanTilt": -0.0044, "stdTilt": 0.916, "meanEcc": 0.0237, "stdEcc": 0.0582, "meanInc": -0.031, "stdInc": 17.5778, "meanOrbPer": 1332.3433, "stdOrbPer": 32409.3893, "meanRad": 4334.9637, "stdRad": 5128.2822, "meanRotPer": 20.6322, "stdRotPer": 61.1736, "meanPress": 14831.3194, "stdPress": 211027.6474, "meanTemp": 104.8767, "stdTemp": 195.9486},
    "icy body moon": {"meanMass": 0.0181, "stdMass": 0.1776, "meanGrav": 0.0854, "stdGrav": 0.1112, "meanTilt": -0.0046, "stdTilt": 0.8075, "meanEcc": 0.0118, "stdEcc": 0.0369, "meanInc": -0.0569, "stdInc": 22.701, "meanOrbPer": 77.4856, "stdOrbPer": 276.4441, "meanRad": 1399.5289, "stdRad": 1746.7363, "meanRotPer": 21.8933, "stdRotPer": 43.6979, "meanPress": 47.8463, "stdPress": 4796.7091, "meanTemp": 84.202, "stdTemp": 105.1213},
    "metal rich body": {"meanMass": 0.5361, "stdMass": 1.4286, "meanGrav": 1.0148, "stdGrav": 1.2492, "meanTilt": -0.0045, "stdTilt": 0.7431, "meanEcc": 0.0168, "stdEcc": 0.0567, "meanInc": -0.0213, "stdInc": 16.4608, "meanOrbPer": 39.795, "stdOrbPer": 32335.8862, "meanRad": 3024.364, "stdRad": 3539.1499, "meanRotPer": 7.1426, "stdRotPer": 19.6428, "meanPress": 138059.0238, "stdPress": 18039041.3784, "meanTemp": 1494.4781, "stdTemp": 1800.576},
    "metal rich body moon": {"meanMass": 0.0036, "stdMass": 0.0322, "meanGrav": 0.1382, "stdGrav": 0.1762, "meanTilt": -0.0049, "stdTilt": 0.6041, "meanEcc": 0.0049, "stdEcc": 0.0225, "meanInc": -0.109, "stdInc": 38.8956, "meanOrbPer": 8.8889, "stdOrbPer": 29.7075, "meanRad": 511.1272, "stdRad": 634.9353, "meanRotPer": 5.3985, "stdRotPer": 13.4091, "meanPress": 23.2187, "stdPress": 9696.0802, "meanTemp": 1125.9144, "stdTemp": 1133.5205},
    "rocky ice body": {"meanMass": 0.6842, "stdMass": 1.4364, "meanGrav": 0.5775, "stdGrav": 0.6741, "meanTilt": -0.0043, "stdTilt": 0.9358, "meanEcc": 0.0213, "stdEcc": 0.0521, "meanInc": -0.0131, "stdInc": 9.3559, "meanOrbPer": 1244.6686, "stdOrbPer": 19155.6827, "meanRad": 5047.3398, "stdRad": 5622.709, "meanRotPer": 24.9787, "stdRotPer": 62.4842, "meanPress": 12565.3419, "stdPress": 181428.3321, "meanTemp": 208.8046, "stdTemp": 327.7442},
    "rocky ice body moon": {"meanMass": 0.0146, "stdMass": 0.0402, "meanGrav": 0.136, "stdGrav": 0.1569, "meanTilt": -0.0049, "stdTilt": 0.6473, "meanEcc": 0.0075, "stdEcc": 0.0295, "meanInc": -0.1493, "stdInc": 37.1121, "meanOrbPer": 40.7858, "stdOrbPer": 92.6314, "meanRad": 1454.5252, "stdRad": 1640.1814, "meanRotPer": 19.6361, "stdRotPer": 31.6009, "meanPress": 84.849, "stdPress": 1682.1475, "meanTemp": 156.7053, "stdTemp": 217.3055},
    "rocky body": {"meanMass": 0.6842, "stdMass": 1.4364, "meanGrav": 0.5775, "stdGrav": 0.6741, "meanTilt": -0.0012, "stdTilt": 0.6725, "meanEcc": 0.0299, "stdEcc": 0.073, "meanInc": -0.0131, "stdInc": 9.3559, "meanOrbPer": 1244.6686, "stdOrbPer": 19155.6827, "meanRad": 5047.3398, "stdRad": 5622.709, "meanRotPer": 24.9787, "stdRotPer": 62.4842, "meanPress": 12565.3419, "stdPress": 181428.3321, "meanTemp": 208.8046, "stdTemp": 327.7442},
    "rocky body moon": {"meanMass": 0.0121, "stdMass": 0.0636, "meanGrav": 0.1361, "stdGrav": 0.1651, "meanTilt": -0.0045, "stdTilt": 0.7855, "meanEcc": 0.0119, "stdEcc": 0.0366, "meanInc": -0.053, "stdInc": 22.9972, "meanOrbPer": 22.3625, "stdOrbPer": 64.2106, "meanRad": 1121.9343, "stdRad": 1318.8036, "meanRotPer": 11.7241, "stdRotPer": 34.2495, "meanPress": 2.0704, "stdPress": 841.9282, "meanTemp": 156.7053, "stdTemp": 217.3055},
    "water giant": {"meanMass": 65.6381, "stdMass": 88.9537, "meanGrav": 5.2977, "stdGrav": 6.3643, "meanTilt": -0.002, "stdTilt": 1.2065, "meanEcc": 0.0422, "stdEcc": 0.0702, "meanInc": -0.0122, "stdInc": 17.52, "meanOrbPer": 6682.7014, "stdOrbPer": 8473.0567, "meanRad": 21304.0201, "stdRad": 21430.9222, "meanRotPer": 2.141, "stdRotPer": 25.6108, "meanTemp": 177.3021, "stdTemp": 183.4611},
    "water giant moon": {"meanMass": 32.3335, "stdMass": 33.847, "meanGrav": 3.0105, "stdGrav": 3.0581, "meanTilt": -0.0178, "stdTilt": 0.3242, "meanEcc": 0, "stdEcc": 0, "meanInc": -3.689, "stdInc": 49.8002, "meanOrbPer": 1012.402, "stdOrbPer": 1058.2208, "meanRad": 20671.7083, "stdRad": 20704.9192, "meanRotPer": 1.3031, "stdRotPer": 1.6669, "meanTemp": 163.0412, "stdTemp": 163.2902},
    "water world": {"meanMass": 1.5501, "stdMass": 4.2285, "meanGrav": 1.0469, "stdGrav": 1.2012, "meanTilt": -0.0047, "stdTilt": 0.9393, "meanEcc": 0.029, "stdEcc": 0.0781, "meanInc": -0.0337, "stdInc": 17.3069, "meanOrbPer": 1061.164, "stdOrbPer": 3662.2637, "meanRad": 6127.881, "stdRad": 6583.8553, "meanRotPer": 28.5078, "stdRotPer": 90.9659, "meanPress": 6482865.1028, "stdPress": 44764861.862, "meanTemp": 318.3108, "stdTemp": 328.1222},
    "water world moon": {"meanMass": 0.3514, "stdMass": 0.5495, "meanGrav": 0.5327, "stdGrav": 0.5633, "meanTilt": -0.0074, "stdTilt": 0.4866, "meanEcc": 0.0119, "stdEcc": 0.0366, "meanInc": -0.6084, "stdInc": 47.3019, "meanOrbPer": 95.5885, "stdOrbPer": 165.1347, "meanRad": 4869.4239, "stdRad": 5053.1573, "meanRotPer": 44.1077, "stdRotPer": 63.0166, "meanPress": 29.079, "stdPress": 114.1393, "meanTemp": 283.3591, "stdTemp": 288.7738}
}

# Define the C-type structure for finding the game window
class RECT(ctypes.Structure):
    _fields_ = [
        ('left', ctypes.c_long),
        ('top', ctypes.c_long),
        ('right', ctypes.c_long),
        ('bottom', ctypes.c_long)
    ]

def smart_round(val):
    abs_val = abs(val)
    if abs_val < 0.01:
        return round(val, 3)
    elif abs_val < 0.1:
        return round(val, 2)
    elif abs_val < 10:
        return round(val, 1)
    else:
        # Returning as an integer strips the trailing .0 for large numbers
        return int(round(val, 0))

def format_earth_time(seconds):
    abs_sec = abs(seconds)
    days_total = abs_sec / 86400.0
    u = lambda val, name: f"{val:,} {name if val == 1 else name + 's'}"
    
    if days_total >= 365:
        years = int(days_total // 365)
        days = int(days_total % 365)
        return f"{u(years, 'Year')} {u(days, 'Day')}" if days > 0 else f"{u(years, 'Year')}"
    elif days_total >= 2:
        days = int(days_total)
        hours = int((abs_sec % 86400) // 3600)
        return f"{u(days, 'Day')} {u(hours, 'Hour')}" if hours > 0 else f"{u(days, 'Day')}"
    elif abs_sec >= 3600:
        hours = int(abs_sec // 3600)
        mins = int((abs_sec % 3600) // 60)
        return f"{u(hours, 'Hour')} {u(mins, 'Minute')}" if mins > 0 else f"{u(hours, 'Hour')}"
    elif abs_sec >= 60:
        mins = int(abs_sec // 60)
        secs = int(abs_sec % 60)
        return f"{u(mins, 'Minute')} {u(secs, 'Second')}" if secs > 0 else f"{u(mins, 'Minute')}"
    else:
        secs = max(1, int(round(abs_sec)))
        return f"{u(secs, 'Second')}"

# Function to calculate z-Scores and return the exact HUD string
def evaluate_anomaly(value, mean, std_dev, stat_name, high_adj, low_adj):
    if std_dev == 0:
        return None
        
    z = (value - mean) / std_dev
    
    if z > 5.0:
        return f"{high_adj} {stat_name} (1 in ~1.75 Million)".lower()
    elif z > 4.0:
        return f"{high_adj} {stat_name} (1 in ~32,000)".lower()
    elif z > 3.0:
        return f"{high_adj} {stat_name} (1 in ~1,000)".lower()
    elif z > 2.0:
        return f"{high_adj} {stat_name} (Top 2%)".lower()
    elif z > 1.0:
        return f"{high_adj} {stat_name} (Top 16%)".lower()
    elif z < -5.0 and low_adj:
        return f"{low_adj} {stat_name} (1 in ~1.75 Million)".lower()
    elif z < -4.0 and low_adj:
        return f"{low_adj} {stat_name} (1 in ~32,000)".lower()
    elif z < -3.0 and low_adj:
        return f"{low_adj} {stat_name} (1 in ~1,000)".lower()
    elif z < -2.0 and low_adj:
        return f"{low_adj} {stat_name} (Bottom 2%)".lower()
    elif z < -1.0 and low_adj:
        return f"{low_adj} {stat_name} (Bottom 16%)".lower()
        
    return None

def dashboard_entry(cmdr, is_beta, entry):
    global SUMMARY_VISIBLE, CURRENT_FOCUS, ACTIVE_SCAN_THREAD
    
    # GuiFocus is grabbed from Status.json
    if 'GuiFocus' in entry:
        CURRENT_FOCUS = entry['GuiFocus']
        
        # 9 is the FSS
        if CURRENT_FOCUS != 9:
            ACTIVE_SCAN_THREAD = 0
            wipe_scan_ui()
            # Render if there are anomalies found and it isn't already visible
            if len(SYSTEM_SUMMARY) > 0 and not SUMMARY_VISIBLE:
                payloads = [{"id": "system_summary_title", "shape": "text", "text": "- - - -  system scan complete  - - - -", "color": "#FFFFFF", "size": "huge", "x": 500, "y": 50, "ttl": 9999}]
                
                current_y = 100
                wrap_gap = 16
                
                # Loop through up to 15 possible wrapped lines
                for i in range(15):
                    if i < len(SYSTEM_SUMMARY):
                        line_text = SYSTEM_SUMMARY[i].lower()
                        payloads.append({"id": f"system_summary_text_{i}", "shape": "text", "text": line_text, "color": "#FFA500", "size": "large", "x": 460, "y": current_y, "ttl": 9999})
                        current_y += wrap_gap
                    else:
                        payloads.append({"id": f"system_summary_text_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 960, "y": 100, "ttl": 1})
                        
                try:
                    import socket, json
                    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    client.settimeout(0.5)
                    client.connect(('localhost', 5010))
                    client.sendall("".join(json.dumps(p) + "\n" for p in payloads).encode('utf-8'))
                    client.close()
                except:
                    pass
                    
                SUMMARY_VISIBLE = True
                
        else:
            if SUMMARY_VISIBLE:
                payloads = [{"id": "system_summary_title", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 960, "y": 50, "ttl": 1}]
                for i in range(15):
                    payloads.append({"id": f"system_summary_text_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 960, "y": 100, "ttl": 1})
                    
                try:
                    import socket, json
                    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    client.settimeout(0.5)
                    client.connect(('localhost', 5010))
                    client.sendall("".join(json.dumps(p) + "\n" for p in payloads).encode('utf-8'))
                    client.close()
                except:
                    pass
                    
                SUMMARY_VISIBLE = False

def plugin_start3(plugin_dir):
    sys.stderr.write("Extra Science: Plugin loaded and ready.\n")
    return "Extra Science"

def plugin_stop():
    wipe_overlay()

def send_to_overlay(element_id, text_string, color, x_pos, y_pos, time_to_live=0, text_size="large"):
    payload = {
        "id": element_id,
        "shape": "text",
        "text": text_string,
        "color": color, 
        "size": text_size,
        "x": x_pos, 
        "y": y_pos,
        "ttl": time_to_live
    }
    
    try:
        import socket
        import json
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(1)
        client.connect(('localhost', 5010))
        message = json.dumps(payload) + '\n'
        client.sendall(message.encode('utf-8'))
        client.close()
    except Exception as e:
        import sys
        sys.stderr.write(f"Extra Science Error: {str(e)}\n")

def wipe_overlay():
    payloads = [
        {"id": "anomaly_title", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 100, "y": 170, "ttl": 1},
        {"id": "system_summary_title", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 960, "y": 50, "ttl": 1}
    ]
    
    for i in range(40):
        payloads.append({"id": f"anomaly_label_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 50, "y": 216, "ttl": 1})
        payloads.append({"id": f"anomaly_value_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 250, "y": 216, "ttl": 1})
    
    for i in range(15):
        payloads.append({"id": f"system_summary_text_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 960, "y": 100, "ttl": 1})
        
    # Send the batch over a single, fast connection
    try:
        import socket, json
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(0.1) 
        client.connect(('localhost', 5010))
        
        # Stitch all 81 JSON objects together
        bulk_message = "".join(json.dumps(p) + "\n" for p in payloads)
        
        client.sendall(bulk_message.encode('utf-8'))
        client.close()
    except:
        pass

hud_labels = []
hud_values = []

def add_hud_row(label, value, wrap_width=20):
        
    # Chop the value into a list of strings if it exceeds the wrap_width
    wrapped_values = textwrap.wrap(value, width=wrap_width)
    
    if not wrapped_values:
        return

    # Add the label and the first line of the wrapped value
    hud_labels.append(label)
    hud_values.append(wrapped_values[0])
    
    # For every extra line the value spills over, add a blank label
    for extra_line in wrapped_values[1:]:
        hud_labels.append("")
        hud_values.append(extra_line)
        
def wipe_scan_ui():
    payloads = [{"id": "anomaly_title", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 100, "y": 170, "ttl": 1}]
    for i in range(40):
        payloads.append({"id": f"anomaly_label_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 125, "y": 316, "ttl": 1})
        payloads.append({"id": f"anomaly_value_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 275, "y": 316, "ttl": 1})
        
    try:
        import socket, json
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(0.1) 
        client.connect(('localhost', 5010))
        client.sendall("".join(json.dumps(p) + "\n" for p in payloads).encode('utf-8'))
        client.close()
    except:
        pass

def get_dynamic_pixels():
    hwnd = ctypes.windll.user32.FindWindowW(None, "Elite - Dangerous (CLIENT)")
    if not hwnd:
        return [(1206, 252), (1211, 252), (1216, 252)]
        
    rect = RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    
    target_x = rect.left + int(width * 0.50)
    
    return [
        (target_x, rect.top + int(height * 0.170)),
        (target_x, rect.top + int(height * 0.175)),
        (target_x, rect.top + int(height * 0.180)),
        (target_x, rect.top + int(height * 0.185)),
        (target_x, rect.top + int(height * 0.190))
    ]

def check_pixel_brightness(x, y):
    hdc = ctypes.windll.user32.GetDC(0)
    color = ctypes.windll.gdi32.GetPixel(hdc, x, y)
    ctypes.windll.user32.ReleaseDC(0, hdc)
    
    red = color & 0xFF
    green = (color >> 8) & 0xFF
    blue = (color >> 16) & 0xFF
    return (red + green + blue) / 3

def monitor_fss_unzoom(thread_id):
    global ACTIVE_SCAN_THREAD
    pixels_to_check = get_dynamic_pixels()
    
    # Wait for the UI text to actually appear
    ui_appeared = False
    for _ in range(100):
    
        if ACTIVE_SCAN_THREAD != thread_id:
            return
            
        max_brightness = max(check_pixel_brightness(x, y) for x, y in pixels_to_check)
        
        if max_brightness > 100:
            ui_appeared = True
            break
        time.sleep(0.2)

    if not ui_appeared:
        sys.stderr.write("Extra Science: Pixel check timed out waiting for FSS UI.\n")
        return
        
    # Wait for the UI to go dark
    dark_streak = 0
    while True:
    
        if ACTIVE_SCAN_THREAD != thread_id:
            return
        
        max_brightness = max(check_pixel_brightness(x, y) for x, y in pixels_to_check)
        
        if max_brightness < 40:
            dark_streak += 1
        else:
            dark_streak = 0
        if dark_streak >= 4:
            wipe_scan_ui()
            break 
        time.sleep(0.1) 


# --- DRAW THE OVERLAY ---

def journal_entry(cmdr, is_beta, system, station, entry, state):
    
    # Wipe the cache clean when you enter a new star system
    if entry.get('event') in ['FSDJump', 'Location']:
        SYSTEM_BODIES.clear()
        SYSTEM_SUMMARY.clear()
        wipe_overlay()
        
        global SUMMARY_VISIBLE
        SUMMARY_VISIBLE = False
        
    if entry.get('event') == 'Scan':
        
        # Save every scanned body to the system cache
        body_id = entry.get('BodyID')
        if body_id is not None:
            SYSTEM_BODIES[body_id] = entry
        
        # Instantly abort the script if the scanned body is a star or if we're not in FSS
        if 'StarType' in entry or CURRENT_FOCUS != 9:
            return
            
        body_name = entry.get('BodyName')
        if not body_name:
            return
            
        planet_class = entry.get('PlanetClass', '').lower()
            
        # Pull body hierarchy and states
        parents = entry.get('Parents', [])
        
        is_moon = False
        for parent in parents:
            if 'Planet' in parent:
                is_moon = True
                break
                
        # If the immediate parent is a barycenter ("Null"), it's a binary pair
        is_binary = False
        if parents and 'Null' in parents[0]:
            is_binary = True
            
        is_tidally_locked = entry.get('TidalLock', False)
        
        # The master flag to skip orbital/rotational UI elements
        skip_orbital_stats = is_moon or is_binary
        
        hud_labels.clear()
        hud_values.clear()
        
        # --- ANOMALIES BLOCK ---
        
        atmo_str = entry.get('AtmosphereType', entry.get('Atmosphere', '')).lower()
        has_atmosphere = bool(atmo_str and atmo_str != "none")
        anomalies_found = []
        
        lookup_key = planet_class
        if is_moon:
            lookup_key += " moon"
            
        if lookup_key in ASTRO_DATA:
            current = ASTRO_DATA[lookup_key]
            
        if 'MassEM' in entry:
            anomaly = evaluate_anomaly(entry['MassEM'], current['meanMass'], current['stdMass'], "mass", "high", "low")
            if anomaly: anomalies_found.append(anomaly)
                
        if 'SurfaceGravity' in entry:
            grav_g = entry['SurfaceGravity'] / 9.80665
            anomaly = evaluate_anomaly(grav_g, current['meanGrav'], current['stdGrav'], "gravity", "high", "low")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'AxialTilt' in entry and not skip_orbital_stats:
            anomaly = evaluate_anomaly(abs(entry['AxialTilt']), abs(current['meanTilt']), current['stdTilt'], "tilt", "steep", "shallow")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'Eccentricity' in entry and not skip_orbital_stats:
            # The empty string for low_adj prevents "extraordinarily low eccentricity"
            anomaly = evaluate_anomaly(entry['Eccentricity'], current['meanEcc'], current['stdEcc'], "eccentricity", "high", "")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'OrbitalInclination' in entry and not skip_orbital_stats:
            anomaly = evaluate_anomaly(abs(entry['OrbitalInclination']), abs(current['meanInc']), current['stdInc'], "inclination", "steep", "shallow")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'OrbitalPeriod' in entry:
            # Convert raw seconds into days to match the ED Astro standard deviations
            orb_days = entry['OrbitalPeriod'] / 86400.0
            anomaly = evaluate_anomaly(orb_days, current['meanOrbPer'], current['stdOrbPer'], "year length", "long", "short")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'RotationPeriod' in entry and not is_tidally_locked:
            # Convert raw seconds into days to match the ED Astro standard deviations
            rot_days = abs(entry['RotationPeriod']) / 86400.0
            anomaly = evaluate_anomaly(rot_days, current['meanRotPer'], current['stdRotPer'], "day length", "long", "short")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'Radius' in entry:
            rad_km = entry['Radius'] / 1000.0
            anomaly = evaluate_anomaly(rad_km, current['meanRad'], current['stdRad'], "radius", "large", "small")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'SurfacePressure' in entry and "giant" not in planet_class and has_atmosphere and entry['SurfacePressure'] > 0:
            # Convert raw Pascals into Atmospheres to match the ED Astro standard deviations
            atm = entry['SurfacePressure'] / 101325.0
            anomaly = evaluate_anomaly(atm, current['meanPress'], current['stdPress'], "pressure", "high", "low")
            if anomaly: anomalies_found.append(anomaly)
            
        if 'SurfaceTemperature' in entry:
            anomaly = evaluate_anomaly(entry['SurfaceTemperature'], current['meanTemp'], current['stdTemp'], "temperature", "high", "low")
            if anomaly: anomalies_found.append(anomaly)
        
        is_landable = entry.get('Landable', False)
        
        if 'SurfacePressure' in entry and "giant" not in planet_class and has_atmosphere and entry['SurfacePressure'] > 0:
            primary_gas = ""
            if 'AtmosphereComposition' in entry and len(entry['AtmosphereComposition']) > 0:
                # Sort the gases by percentage from highest to lowest
                gases = sorted(entry['AtmosphereComposition'], key=lambda x: x.get('Percent', 0), reverse=True)
                
                # Grab the name of the top gas
                raw_gas = gases[0].get('Name', '')
                
                primary_gas = raw_gas.replace("Dioxide", " Dioxide").replace("Monoxide", " Monoxide").title()
            
            else:
                raw_gas = entry.get('AtmosphereType', entry.get('Atmosphere', ''))
                primary_gas = raw_gas.title()
                
            if "oxygen" in primary_gas.lower():
                anomaly = "rare atmosphere type (oxygen)"
                anomalies_found.append(anomaly)
            elif "silicate" in primary_gas.lower():
                anomaly = "rare atmosphere type (silicate)"
                anomalies_found.append(anomaly)
            elif "water" in primary_gas.lower():
                anomaly = "rare atmosphere type (water)"
                anomalies_found.append(anomaly)
            elif "iron" in primary_gas.lower():
                anomaly = "rare atmosphere type (metallic)"
                anomalies_found.append(anomaly)
            
        # Base Rarity Score
        body_score = 0
        if "helium" in planet_class or "water giant" in planet_class:
            body_score += 8
        elif "earth" in planet_class:
            body_score += 4
        elif "ammonia world" in planet_class or "water world" in planet_class:
            body_score += 2

        # Tally the score by parsing the generated anomaly strings
        for anom in anomalies_found:
            if "million" in anom:
                body_score += 5
            elif "~32,000" in anom:
                body_score += 4 
            elif "~1,000" in anom:
                body_score += 3
            elif "2%" in anom:
                body_score += 2
            elif "16%" in anom:
                body_score += 1
                
        # Render the final Discovery Type based on the total score
        if body_score > 0:
            if body_score >= 20:
                discovery_type = "mythical"
            elif body_score >= 16:
                discovery_type = "legendary"
            elif body_score >= 12:
                discovery_type = "exceptional"
            elif body_score >= 8:
                discovery_type = "extraordinary"
            elif body_score >= 4:
                discovery_type = "rare"
            elif body_score >= 2:
                discovery_type = "uncommon"
            else:
                discovery_type = "notable"
                
            # Renders as "Rare (Score: 4)" so you can see the math working
            add_hud_row("Discovery Type:", f"{discovery_type} (Level {body_score})")
            add_hud_row("", "")
            
        # Render the Anomalies list directly underneath
        if anomalies_found:
            for i, anom in enumerate(anomalies_found):
                label = "Anomalies:" if i == 0 else ""
                add_hud_row(label, anom)
            
            if body_id in SYSTEM_BODIES:
                SYSTEM_BODIES[body_id]['StoredAnomalies'] = anomalies_found
                # Save the rarity tier so the summary can use it instead of the full list
                if body_score > 0:
                    SYSTEM_BODIES[body_id]['DiscoveryType'] = discovery_type
        
        # --- END OF ANOMALIES BLOCK ---
        
        # --- GAS GIANT BLOCK ---
        
        if not anomalies_found:
            add_hud_row("", "")
        
        cloud_layers = ""
        upper_layers = ""
        lower_layers = ""
        all_layers = ""
        
        if "sudarsky class i gas giant" in planet_class:
            
            rand_comp = [
                        "ammonia, carbon compounds", 
                        "ammonium hydrosulfide, carbon compounds",
                        "ammonium bisulfide, carbon compounds",
                        "ammonium hydrogen sulfide, carbon compounds",
                        "ammonia", 
                        "ammonium hydrosulfide",
                        "ammonium bisulfide",
                        "ammonium hydrogen sulfide"
                    ]
                    
            cloud_layers = "discrete layers"
            all_layers = random.choice(rand_comp)
            
        elif "sudarsky class ii gas giant" in planet_class:
            
            rand_comp = [
                        "water ice crystals", 
                        "crystalline water ice",
                        "frozen water"
                    ]
                    
            cloud_layers = "discrete layers"
            all_layers = random.choice(rand_comp)
            
        elif "sudarsky class iii gas giant" in planet_class:
            
            rand_comp = [
                        "methane"
                    ]
                    
            cloud_layers = "homogenous"
            all_layers = random.choice(rand_comp)
            
        elif "sudarsky class iv gas giant" in planet_class:
            
            rand_comp1 = [
                        "carbon monoxide, sodium, potassium",
                        "carbon monoxide",
                        "carbon monoxide, sodium",
                        "carbon monoxide, potassium",
                    ]
                    
            rand_comp2 = [
                        "silicates, iron, alkali metals",
                        "silicates",
                        "iron",
                        "alkali metals",
                        "silicates, iron",
                        "silicates, alkali metals",
                        "iron, alkali metals"
                    ]
                    
            cloud_layers = "discrete layers"
            upper_layers = random.choice(rand_comp1)
            lower_layers = random.choice(rand_comp2)
            
        elif "sudarsky class v gas giant" in planet_class:
            
            rand_comp = [
                        "silicate vapor, iron vapor",
                        "iron vapor",
                        "silicate vapor",
                        "metallic vapor"
                    ]
                    
            cloud_layers = "discrete layers"
            all_layers = random.choice(rand_comp)
            
        elif "ammonia based life" in planet_class:
            
            rand_comp1 = [
                        "ammonia", 
                        "ammonium hydrosulfide",
                        "ammonium bisulfide",
                        "ammonium hydrogen sulfide"
                    ]
                    
            rand_comp2 = [
                        "oxygen, carbon compounds"
                    ]
                    
            cloud_layers = "discrete layers"
            upper_layers = random.choice(rand_comp1)
            lower_layers = random.choice(rand_comp2)
            
        elif "water based life" in planet_class:
            
            rand_comp1 = [
                        "water vapor", 
                        "water"
                    ]
                    
            rand_comp2 = [
                        "oxygen, carbon compounds"
                    ]
                    
            cloud_layers = "discrete layers"
            upper_layers = random.choice(rand_comp1)
            lower_layers = random.choice(rand_comp2)
            
        elif "helium gas giant" in planet_class:
            
            rand_comp = [
                        "helium"
                    ]
                    
            cloud_layers = "discrete layers"
            all_layers = random.choice(rand_comp)
            
        elif "helium rich gas giant" in planet_class:
            
            rand_comp = [
                        "hydrogen, helium"
                    ]
                    
            cloud_layers = "discrete layers"
            all_layers = random.choice(rand_comp)
            
        elif "water giant" in planet_class:
            
            rand_comp = [
                        "water vapor", 
                        "water"
                    ]
                    
            cloud_layers = "discrete layers"
            all_layers = random.choice(rand_comp)
            
        if cloud_layers:
            add_hud_row("Cloud Structure:", f"{cloud_layers}")
        if all_layers:
            add_hud_row("Cloud Composition:", f"{all_layers}")
        if upper_layers:
            add_hud_row("Upper Layer:", f"{upper_layers}")
        if lower_layers:
            add_hud_row("Lower Layer:", f"{lower_layers}")
        add_hud_row("", "")
        
        # --- END OF GAS GIANT BLOCK ---
        
        # --- LIFE BLOCK ---
        
        if not cloud_layers:
            add_hud_row("", "")
        
        life_form = ""
        
        if "earth" in planet_class:
            life_form = "diverse carbon-based"
        elif "ammonia world" in planet_class:
            life_form = "ammonia-based microbes"
        elif "ammonia based life" in planet_class:
            life_form = "ammonia-based radioplankton"
        elif "water based life" in planet_class:
            life_form = "water-based radioplankton"
            
        if life_form:
            add_hud_row("life form type:", f"{life_form}")
        
        # --- END OF LIFE BLOCK ---
        
        # --- FEATURES BLOCK ---
        
        surface_features = ""
        is_landable = entry.get('Landable', False)
        
        if "ammonia world" in planet_class:
            surface_features = "ammonia oceans"
        elif "earth" in planet_class or "water world" in planet_class:
            surface_features = "liquid water oceans"
        else:
            # Grab the volcanism string if the planet has it
            raw_volcanism = entry.get('Volcanism', '').lower()
            if raw_volcanism:
                # Strip the redundant word "volcanism"
                clean_volc = raw_volcanism.replace(' volcanism', '')
                
                # Define descriptor pools
                major_options = ["major", "significant", "planet-wide"]
                minor_options = ["minor", "localized", "sparse"]
                
                # Check for the prefix and swap it with a random one
                if clean_volc.startswith('major '):
                    chosen_prefix = random.choice(major_options)
                    clean_volc = clean_volc.replace('major ', f"{chosen_prefix} ", 1)
                elif clean_volc.startswith('minor '):
                    chosen_prefix = random.choice(minor_options)
                    clean_volc = clean_volc.replace('minor ', f"{chosen_prefix} ", 1)
                    
                if not is_landable and "magma" in clean_volc:
                    magma_suffixes = [
                        " flows", 
                        " volcanoes",
                        " fountains",
                        " vents"
                    ]
                    clean_volc += random.choice(magma_suffixes)
                    
                if is_landable and "magma" in clean_volc:
                    magma_suffixes = " vents"
                    clean_volc += magma_suffixes
                    
                surface_features = clean_volc.lower()
                
        if surface_features:
            add_hud_row("surface features:", f"{surface_features}")
            add_hud_row("", "")
        
        # --- END OF FEATURES BLOCK ---
        
        # --- TEMPERATURE BLOCK ---
        
        if not surface_features:
            add_hud_row("", "")
        
        if 'SurfaceTemperature' in entry:
            raw_kelvin = entry['SurfaceTemperature']
            
            # --- Configuration ---
            
            # Set this to "K", "C", or "F" to match your preferred scale
            temp_scale = "F"
            
            # ---------------------
            
            # Math conversions
            if temp_scale == "C":
                calc_temp = raw_kelvin - 273.15
                unit_str = "°C"
            elif temp_scale == "F":
                calc_temp = (raw_kelvin - 273.15) * 9/5 + 32
                unit_str = "°F"
            else:
                calc_temp = raw_kelvin
                unit_str = "°K"
                
            # Smart round and add commas for large numbers
            final_temp_str = f"{smart_round(calc_temp):,}"
            if "giant" in planet_class:
                add_hud_row("Cloud Temperature:", f"{final_temp_str} {unit_str}")
            else:
                add_hud_row("Surface Temperature:", f"{final_temp_str} {unit_str}")
            
            # Temperature descriptors
            if 500 <= raw_kelvin < 1000:
                desc = random.choice([
                    "Yeowch", 
                    "Hot enough to fry an egg", 
                    "Hotter than the boiling point of water", 
                    "Nice and toasty"
                ])
                add_hud_row("Temperature Descriptor:", f"{desc}")
                
            elif raw_kelvin >= 1000:
                desc = random.choice([
                    "Yeowch", 
                    "Hot enough to vaporise an egg instantly", 
                    "Hotter than a class T star",
                    "Very toasty"
                ])
                add_hud_row("Temperature Descriptor:", f"{desc}")
        
        # --- END OF TEMPERATURE BLOCK ---
        
        # --- SURFACE PRESSURE BLOCK ---
        
        atmo_str = entry.get('AtmosphereType', entry.get('Atmosphere', '')).lower()
        has_atmosphere = bool(atmo_str and atmo_str != "none")
        
        if 'SurfacePressure' in entry and "giant" not in planet_class and has_atmosphere:
            raw_pascals = entry['SurfacePressure']
            
            if raw_pascals <= 0:
                add_hud_row("Surface Pressure:", "Bugged (0 kPa)")
            else:
                # Math conversions
                kpa = raw_pascals / 1000.0
                atm = raw_pascals / 101325.0
                
                # High pressure (does not display kPa)
                if atm >= 10:
                    add_hud_row("Surface Pressure:", f"{smart_round(atm):,}x Earth's")
                
                # Low pressure (displays kPa and fractional comparison)
                else:
                    if atm >= 1.25:
                        comp_str = f"{smart_round(atm)}x Earth's"
                    elif atm >= 0.75:
                        comp_str = "~1.0x Earth's"
                    elif atm >= 0.5:
                        comp_str = "< 0.75x Earth's"
                    elif atm >= 0.1:
                        comp_str = "< 0.5x Earth's"
                    elif atm >= 0.01:
                        comp_str = "< 0.1x Earth's"
                    else:
                        comp_str = "< 0.01x Earth's"
                        
                    add_hud_row("Surface Pressure:", f"{smart_round(kpa):,} kPa ({comp_str})")
        
        # --- END OF SURFACE PRESSURE BLOCK ---
        
        # --- SKY COLOR BLOCK ---
        
        atmo_str = entry.get('AtmosphereType', entry.get('Atmosphere', '')).lower()
        has_atmosphere = bool(atmo_str and atmo_str != "none")
        
        if has_atmosphere and "giant" not in planet_class:
            
            # Mapping of gas strings to daytime and sunset colors
            def get_gas_colors(gas_name):
                g = gas_name.lower()
                if "methane" in g: return ["orange", "green"], ["red", "green"]
                if "nitrogen" in g: return ["blue"], ["blue", "yellow"]
                if "argon" in g: return ["orange", "green"], ["red", "green"]
                if "car" in g: return ["blue", "yellow"], ["yellow", "orange"] 
                if "neon" in g: return ["navy blue", "black"], ["navy blue", "black"]
                if "ammonia" in g: return ["red", "orange"], ["green", "yellow"]
                if "sulphur" in g or "sulfur" in g: return ["blue", "brown"], ["navy blue", "yellow"]
                if "water" in g: return ["dark blue"], ["dark blue", "black"]
                if "helium" in g: return ["dark blue", "black"], ["dark blue", "yellow", "green"]
                if "oxygen" in g: return ["pink", "blue"], ["pink", "blue", "yellow"]
                if "silicate" in g: return ["brown"], ["pink", "black"]
                return [], []
            
            day_colors = []
            sunset_colors = []
            
            # Extract and evaluate up to 3 gases from the array
            if 'AtmosphereComposition' in entry and len(entry['AtmosphereComposition']) > 0:
                gases = sorted(entry['AtmosphereComposition'], key=lambda x: x.get('Percent', 0), reverse=True)
                
                for i, gas in enumerate(gases[:3]):
                    gas_pct = gas.get('Percent', 0)
                    
                    # Primary gas always contributes, secondary / tertiary must be >= 20%
                    if i == 0 or gas_pct >= 20.0:
                        d_cols, s_cols = get_gas_colors(gas.get('Name', ''))
                        
                        # Add colors while preventing duplicates
                        for c in d_cols:
                            if c not in day_colors: day_colors.append(c)
                        for c in s_cols:
                            if c not in sunset_colors: sunset_colors.append(c)
                            
            # Fallback for systems missing the composition array
            elif atmo_str:
                d_cols, s_cols = get_gas_colors(atmo_str)
                day_colors.extend(d_cols)
                sunset_colors.extend(s_cols)

            if day_colors and sunset_colors:
                # Trim to a maximum of 3 colors based on a priority array
                priority = ["blue", "red", "yellow", "green", "black", "dark blue", "pink", "brown", "orange", "navy blue"]
                
                if len(day_colors) > 3:
                    day_colors = [c for c in priority if c in day_colors][:3]
                if len(sunset_colors) > 3:
                    sunset_colors = [c for c in priority if c in sunset_colors][:3]
                
                # Format strings cleanly for the HUD
                def format_color_list(colors):
                    colors = [c.title() for c in colors]
                    if len(colors) == 1:
                        return colors[0]
                    elif len(colors) == 2:
                        return f"{colors[0]} & {colors[1]}"
                    else:
                        return f"{', '.join(colors[:-1])} & {colors[-1]}"

                add_hud_row("Daytime Sky Color:", format_color_list(day_colors))
                add_hud_row("Sunset Sky Color:", format_color_list(sunset_colors))
                
        # --- END OF SKY COLOR BLOCK ---
        
        # --- CLIMATE BLOCK ---
        
        climate_str = ""
        
        if 'SurfaceTemperature' in entry and has_atmosphere and "giant" not in planet_class:
            raw_kelvin = entry['SurfaceTemperature']
            
            if 311 <= raw_kelvin < 333:
                rand_loc = random.choice([
                    "Riyadh", 
                    "Death Valley"
                ])
                climate_str = f"Hot Desert (Bwh / {rand_loc})"
            elif 301 <= raw_kelvin < 311:
                rand_loc = random.choice([
                    "Mombasa", 
                    "Lagos",
                    "Kigali"
                ])
                climate_str = f"savannah (AS / {rand_loc})"
            elif 293 <= raw_kelvin < 301:
                rand_loc = random.choice([
                    "Miami", 
                    "Pago Pago",
                    "Hilo"
                ])
                climate_str = f"tropical (AF / {rand_loc})"
            elif 288 <= raw_kelvin < 293:
                rand_loc = random.choice([
                    "Asunción", 
                    "Brisbane",
                    "Atlanta"
                ])
                climate_str = f"Subtropical (CFB / {rand_loc})"
            elif 283 <= raw_kelvin < 288:
                rand_loc = random.choice([
                    "Amsterdam", 
                    "Madrid",
                    "Vancouver"
                ])
                climate_str = f"temperate (CFB / {rand_loc})"
            elif 278 <= raw_kelvin < 283:
                rand_loc = random.choice([
                    "Reykjavík", 
                    "Auckland Islands",
                    "Tierra del Fuego"
                ])
                climate_str = f"subpolar (CFC / {rand_loc})"
            elif 253 <= raw_kelvin < 278:
                rand_loc = random.choice([
                    "Nova Scotia", 
                    "Nuuk",
                    "Svalbard"
                ])
                climate_str = f"tundra (ET / {rand_loc})"
            elif 173 <= raw_kelvin < 253:
                rand_loc = random.choice([
                    "Antarctica", 
                    "Grise Fiord",
                    "Northern Siberia"
                ])
                climate_str = f"polar (EF / {rand_loc})"
                
            if climate_str:
                add_hud_row("Climate Estimation:", f"{climate_str}")
                
        # --- END OF CLIMATE BLOCK ---
        
        # --- WEATHER BLOCK ---
        
        weather_str = ""
        
        if has_atmosphere and "giant" not in planet_class and 'SurfacePressure' in entry:
        
            raw_pascals = entry['SurfacePressure']
            # Math conversions
            kpa = raw_pascals / 1000.0
            atm = raw_pascals / 101325.0
            
            if "water world" in planet_class or "ammonia world" in planet_class:
                rand_severe = random.choice([
                    "destructive", 
                    "severe",
                    "catastrophic",
                    "damaging"
                ])
                rand_weather = random.choice([
                    "cyclones", 
                    "monsoons",
                    "hurricanes",
                    "typhoons",
                    "tempests"
                ])
                rand_weather2 = random.choice([
                    "and squalls",
                    "and supercells"
                ])
                weather_str = f"{rand_severe} {rand_weather} {rand_weather2}"
                if random.random() < 0.5:
                    add_hud_row("Weather System:", f"{weather_str}")
                    add_hud_row("", "")
            elif 0.1 <= atm < 1.25:
                if 'SurfaceTemperature' in entry:
                    raw_kelvin = entry['SurfaceTemperature']
                    if raw_kelvin < 273:
                        rand_weather = random.choice([
                            "earth-like snow", 
                            "earth-like snow squalls",
                            "earth-like blizzards",
                            "earth-like snowstorms",
                            "earth-like ice storms"
                        ])
                        weather_str = f"{rand_weather}"
                        if random.random() < 0.33:
                            add_hud_row("Weather System:", f"{weather_str}")
                            add_hud_row("", "")
                    elif 273 <= raw_kelvin < 373:
                        rand_weather = random.choice([
                            "earth-like"
                        ])
                        weather_str = f"{rand_weather}"
                        if random.random() < 0.33:
                            add_hud_row("Weather System:", f"{weather_str}")
                            add_hud_row("", "")
                    elif raw_kelvin >= 373:
                        rand_weather_adj = random.choice([
                            "boiling",
                            "burning",
                            "scalding",
                            "blisteringly hot"
                        ])
                        rand_weather = random.choice([
                            "squalls",
                            "storms",
                            "supercells",
                            "rain",
                            "rainstorms",
                            "thunderstorms"
                        ])
                        weather_str = f"{rand_weather_adj} {rand_weather}"
                        if random.random() < 0.33:
                            add_hud_row("Weather System:", f"{weather_str}")
                            add_hud_row("", "")
            elif atm >= 1.25:
                if 'SurfaceTemperature' in entry:
                    raw_kelvin = entry['SurfaceTemperature']
                    if raw_kelvin < 273:
                        rand_severe = random.choice([
                            "destructive", 
                            "severe",
                            "catastrophic",
                            "damaging"
                        ])
                        rand_weather = random.choice([
                            "snow squalls",
                            "blizzards",
                            "snowstorms",
                            "ice storms",
                            "icy gales",
                            "katabatic winds"
                        ])
                        weather_str = f"{rand_severe} {rand_weather}"
                        if random.random() < 0.33:
                            add_hud_row("Weather System:", f"{weather_str}")
                            add_hud_row("", "")
                    elif 273 <= raw_kelvin < 373:
                        rand_severe = random.choice([
                            "destructive", 
                            "severe",
                            "catastrophic",
                            "damaging"
                        ])
                        rand_weather = random.choice([
                            "squalls",
                            "storms",
                            "supercells"
                        ])
                        weather_str = f"{rand_severe} {rand_weather}"
                        if random.random() < 0.33:
                            add_hud_row("Weather System:", f"{weather_str}")
                            add_hud_row("", "")
                    elif raw_kelvin >= 373:
                        rand_severe = random.choice([
                            "destructive", 
                            "severe",
                            "catastrophic",
                            "damaging"
                        ])
                        rand_weather_adj = random.choice([
                            "boiling",
                            "burning",
                            "scalding",
                            "blisteringly hot"
                        ])
                        rand_weather = random.choice([
                            "squalls",
                            "storms",
                            "supercells"
                        ])
                        weather_str = f"{rand_severe} {rand_weather_adj} {rand_weather}"
                        if random.random() < 0.33:
                            add_hud_row("Weather System:", f"{weather_str}")
                            add_hud_row("", "")
                            
        
        # --- END OF WEATHER BLOCK ---
        
        # --- YEAR LENGTH BLOCK ---
        
        if not weather_str:
            add_hud_row("", "")
        
        if not skip_orbital_stats:
            if 'OrbitalPeriod' in entry:
                year_str = format_earth_time(entry['OrbitalPeriod'])
                add_hud_row("Year Length:", f"{year_str}")
        
        # --- END OF YEAR LENGTH BLOCK ---
        
        # --- DAY LENGTH BLOCK ---
        
        if not skip_orbital_stats:
            if is_tidally_locked:
                add_hud_row("Day Length:", "Tidally-locked")
            elif 'RotationPeriod' in entry:
                day_str = format_earth_time(entry['RotationPeriod'])
                add_hud_row("Day Length:", f"{day_str}")
                
                if "giant" not in planet_class:
                    sunrise_seconds = abs(entry['RotationPeriod']) / 24.0
                    add_hud_row("Sunrise / Sunset Length:", format_earth_time(sunrise_seconds))
        
        # --- END OF DAY LENGTH BLOCK ---
        
        # --- SEASON BLOCK ---
        
        atmo_str = entry.get('AtmosphereType', entry.get('Atmosphere', '')).lower()
        has_atmosphere = bool(atmo_str and atmo_str != "none")
        
        if not skip_orbital_stats and has_atmosphere and "giant" not in planet_class:
            if is_tidally_locked:
                add_hud_row("Current Season:", "Tidally-locked")
            elif 'MeanAnomaly' in entry and 'AxialTilt' in entry:
                raw_anomaly = entry['MeanAnomaly']
                tilt_deg = abs(entry['AxialTilt'] * (180.0 / 3.14159265))
                
                if tilt_deg >= 3.0:
                    # Divide the 90-degree season into three 30-degree segments
                    phase_index = int((raw_anomaly % 90) / 30)
                    phases = ["Early", "Mid", "Late"]
                    phase = phases[phase_index]
                    
                    # Map the 4 seasonal quadrants
                    if raw_anomaly < 90:
                        n_season, s_season = "Spring", "Autumn"
                    elif raw_anomaly < 180:
                        n_season, s_season = "Summer", "Winter"
                    elif raw_anomaly < 270:
                        n_season, s_season = "Autumn", "Spring"
                    else:
                        n_season, s_season = "Winter", "Summer"
                        
                    add_hud_row("Current Season:", f"{phase} {n_season} (North), {phase} {s_season} (South)")
                
        # --- END OF SEASON BLOCK ---
        
        if len(hud_labels) > 0:
            payloads = []
            final_labels = "\n".join(hud_labels).lower()
            final_values = "\n".join(hud_values).lower()
            
            # Send the title
            title_text = f"- - - -  Extra Science  - - - -".lower()
            payloads.append({"id": "anomaly_title", "shape": "text", "text": title_text, "color": "#FFFFFF", "size": "huge", "x": 160, "y": 180, "ttl": 9999})
            
            # Start at the base coordinate
            current_y = 216
            
            # Define two different line heights
            stat_gap = 20  # For separate rows
            wrap_gap = 16  # For wrapped text lines
            
            for i in range(40):
                if i < len(hud_labels):
                    if i > 0:
                        if hud_labels[i] == "":
                            current_y += wrap_gap
                        else:
                            current_y += stat_gap
                            
                    l_text = hud_labels[i].lower() if hud_labels[i] else ""
                    v_text = hud_values[i].lower() if hud_values[i] else ""
                    
                    payloads.append({"id": f"anomaly_label_{i}", "shape": "text", "text": l_text, "color": "#FFA500", "size": "large", "x": 125, "y": current_y, "ttl": 9999})
                    payloads.append({"id": f"anomaly_value_{i}", "shape": "text", "text": v_text, "color": "#FFFFFF", "size": "large", "x": 275, "y": current_y, "ttl": 9999})
                
                else:
                    payloads.append({"id": f"anomaly_label_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 125, "y": 266, "ttl": 1})
                    payloads.append({"id": f"anomaly_value_{i}", "shape": "text", "text": "", "color": "#000000", "size": "large", "x": 275, "y": 266, "ttl": 1})
            
            try:
                import socket, json
                client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                client.settimeout(0.5) 
                client.connect(('localhost', 5010))
                bulk_message = "".join(json.dumps(p) + "\n" for p in payloads)
                client.sendall(bulk_message.encode('utf-8'))
                client.close()
            except Exception as e:
                import sys
                sys.stderr.write(f"Extra Science Render Error: {str(e)}\n")
            
            global ACTIVE_SCAN_THREAD
            ACTIVE_SCAN_THREAD = time.time()
            
            monitor_thread = threading.Thread(target=monitor_fss_unzoom, args=(ACTIVE_SCAN_THREAD,))
            monitor_thread.daemon = True
            monitor_thread.start()
        
    # --- SHEPHARD MOONS AND CLOSE ORBITS BLOCK ---
        
    elif entry.get('event') == 'FSSAllBodiesFound':
        shepherd_moons = []
        close_orbits = []
        notable_stats = []
        rare_atmos = []
        fast_rotators = []
        
        current_system = entry.get('SystemName', system)
        
        for body_id, body_entry in SYSTEM_BODIES.items():
            full_name = body_entry.get('BodyName', 'Unknown')
            short_name = full_name
            if current_system and full_name.startswith(current_system):
                short_name = full_name[len(current_system):].strip()
            if not short_name:
                short_name = full_name
            
            is_landable = body_entry.get('Landable', False)
            stored_anomalies = body_entry.get('StoredAnomalies', [])
            
            rot_seconds = body_entry.get('RotationPeriod')
            if rot_seconds is not None:
                rot_days = abs(rot_seconds) / 86400
                if rot_days < 0.2:
                    fast_rotators.append(short_name)
            
            for anom in stored_anomalies:
                if "rare atmosphere" in anom:
                    gas_name = anom.split("(")[-1].replace(")", "").title()
                    rare_atmos.append(f"{short_name} ({gas_name})")
            
            discovery_type = body_entry.get('DiscoveryType')
            if discovery_type:
                notable_stats.append(f"{short_name} ({discovery_type.title()})")
                
            parents = body_entry.get('Parents', [])
            sma = body_entry.get('SemiMajorAxis')
            radius = body_entry.get('Radius')
            
            if not (parents and sma and radius):
                continue
                
            direct_parent_dict = parents[0]
            direct_parent_type = list(direct_parent_dict.keys())[0]
            direct_parent_id = direct_parent_dict[direct_parent_type]
            is_close_orbit = False
            
            if direct_parent_type == "Null":
                for sid, s_entry in SYSTEM_BODIES.items():
                    if sid != body_id and s_entry.get('Parents'):
                        s_parent_dict = s_entry['Parents'][0]
                        s_parent_type = list(s_parent_dict.keys())[0]
                        s_parent_id = s_parent_dict[s_parent_type]
                        s_sma = s_entry.get('SemiMajorAxis')
                        
                        if s_parent_id == direct_parent_id and s_sma:
                            s_radius = s_entry.get('Radius', radius)
                            binary_distance = sma + s_sma
                            combined_radii = (radius + s_radius) * 6  # Leaving binary at 6x
                            
                            if binary_distance < combined_radii:
                                is_close_orbit = True
                                break
                                
            else:
                if direct_parent_id in SYSTEM_BODIES:
                    parent_radius = SYSTEM_BODIES[direct_parent_id].get('Radius')
                    if parent_radius:
                        limit = parent_radius * 5
                    
                        if sma < limit:
                            is_close_orbit = True
                        
            if is_close_orbit:
                close_orbits.append(short_name)
                
            is_shepherd = False
            if direct_parent_type == "Planet":
                if direct_parent_id in SYSTEM_BODIES:
                    rings = SYSTEM_BODIES[direct_parent_id].get('Rings', [])
                    for ring in rings:
                        outer_rad = ring.get('OuterRad')
                        if outer_rad and sma <= outer_rad:
                            is_shepherd = True
                            break
                        
            if is_shepherd:
                shepherd_moons.append(short_name)
                
        if close_orbits or shepherd_moons or notable_stats or rare_atmos or fast_rotators:
            summary_lines = []
            
            if shepherd_moons:
                shep_str = f"Shepherd Moons: {', '.join(shepherd_moons)}"
                summary_lines.extend(textwrap.wrap(shep_str, width=60))
                
            if close_orbits:
                if shepherd_moons:
                    summary_lines.append("")
                orbit_str = f"Close Orbits: {', '.join(close_orbits)}"
                summary_lines.extend(textwrap.wrap(orbit_str, width=60))
            
            if fast_rotators:
                if summary_lines:
                    summary_lines.append("")
                fast_str = f"Rapidly Spinning: {', '.join(fast_rotators)}"
                summary_lines.extend(textwrap.wrap(fast_str, width=60))
            
            if rare_atmos:
                if summary_lines:
                    summary_lines.append("")
                atmos_str = f"Rare Atmospheres: {', '.join(rare_atmos)}"
                summary_lines.extend(textwrap.wrap(atmos_str, width=60))
            
            if notable_stats:
                if summary_lines:
                    summary_lines.append("")
                stats_str = f"Anomalies: {', '.join(notable_stats)}"
                summary_lines.extend(textwrap.wrap(stats_str, width=60))
                
            # Save the formatted list of wrapped lines to memory
            SYSTEM_SUMMARY.clear()
            SYSTEM_SUMMARY.extend(summary_lines)
    
# --- END OF DRAW BLOCK ---