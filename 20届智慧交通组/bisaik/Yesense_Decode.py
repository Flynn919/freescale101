"""
Yesense IMU 传感器数据解码模块
版本: 1.0.0
作者: Yesense Technical Support Team
功能: 解码 Yesense IMU 传感器的串口输出数据
使用方法:
    1. 导入模块: from yesense_decoder import YesenseDecoder
    2. 创建实例: decoder = YesenseDecoder()
    3. 处理数据: result = decoder.decode_data(raw_data, data_length)
"""

import serial
from typing import Dict, List, Tuple


class YesenseDecoder:
    # 协议常量
    YIS_HEADER_1ST = 0x59
    YIS_HEADER_2ND = 0x53
    PROTOCOL_MIN_LEN = 7
    PROTOCOL_TID_LEN = 2
    PROTOCOL_PAYLOAD_LEN = 1
    PROTOCOL_CHECKSUM_LEN = 2
    PROTOCOL_TID_POS = 2
    PROTOCOL_PAYLOAD_LEN_POS = 4
    CRC_CALC_START_POS = 2
    PAYLOAD_POS = 5
    TLV_HEADER_LEN = 2

    # 数据ID定义
    DATA_IDS = {
        0x01: ('sensor_temp', 0x02, 0.01),
        0x10: ('acc', 0x0C, 0.000001),
        0x20: ('gyro', 0x0C, 0.000001),
        0x30: ('norm_mag', 0x0C, 0.000001),
        0x31: ('raw_mag', 0x0C, 0.001),
        0x40: ('euler', 0x0C, 0.000001),
        0x41: ('quaternion', 0x10, 0.000001),
        0x50: ('utc', 0x0B, 1),
        0x51: ('samp_timestamp', 0x04, 1),
        0x52: ('dataready_timestamp', 0x04, 1),
        0x68: ('location', 0x14, 0.0000000001),
        0x70: ('speed', 0x0C, 0.001),
        0x80: ('status', 0x01, 1)
    }

    def __init__(self):
        """初始化解码器"""
        self._buffer = bytearray(512)
        self._buffer_len = 0
        self._default_output = {
            'tid': 1, 'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0,
            'q0': 1.0, 'q1': 0.0, 'q2': 0.0, 'q3': 0.0,
            'sensor_temp': 25.0, 'acc_x': 0.0, 'acc_y': 0.0, 'acc_z': 1.0,
            'gyro_x': 0.0, 'gyro_y': 0.0, 'gyro_z': 0.0,
            'norm_mag_x': 0.0, 'norm_mag_y': 0.0, 'norm_mag_z': 0.0,
            'raw_mag_x': 0.0, 'raw_mag_y': 0.0, 'raw_mag_z': 0.0,
            'lat': 0.0, 'longt': 0.0, 'alt': 0.0,
            'vel_e': 0.0, 'vel_n': 0.0, 'vel_u': 0.0,
            'ms': 0, 'year': 2022, 'month': 8, 'day': 31,
            'hour': 12, 'minute': 0, 'second': 0,
            'samp_timestamp': 0, 'dataready_timestamp': 0, 'status': 0
        }

    def decode_data(self, data: bytes, num: int, debug: bool = False) -> Dict:
        """
        解码传感器数据

        参数:
            data: 原始字节数据
            num: 数据长度
            debug: 是否启用调试模式

        返回:
            包含解码后数据的字典，如果解码失败返回None
        """
        # 更新缓冲区
        if self._buffer_len + num > len(self._buffer):
            self._clear_data(self._buffer_len)  # 缓冲区满时清除

        self._buffer[self._buffer_len:self._buffer_len + num] = data[:num]
        self._buffer_len += num

        if debug:
            print(f'Current data length: {num}, Buffer length: {self._buffer_len}')

        # 检查最小帧长度
        if self._buffer_len < self.PROTOCOL_MIN_LEN:
            if debug:
                print('Not enough data for a complete frame')
            return None

        # 查找帧头
        pos = self._find_header()
        if pos is None:
            if debug:
                print('Header not found')
            return None

        # 解析有效载荷长度
        data_len = self._buffer[pos + self.PROTOCOL_PAYLOAD_LEN_POS]
        frame_len = self.PROTOCOL_MIN_LEN + data_len

        if frame_len > self._buffer_len:
            if debug:
                print('Incomplete frame')
            self._clear_data(pos)
            return None

        # 校验和检查
        if not self._verify_checksum(pos, data_len):
            if debug:
                print('Checksum failed')
            self._clear_data(pos + frame_len)
            return None

        # 解析数据
        result = self._default_output.copy()
        result['tid'] = self._buffer[pos + self.PROTOCOL_TID_POS] | (self._buffer[pos + self.PROTOCOL_TID_POS + 1] << 8)

        payload_pos = pos + self.PAYLOAD_POS
        remaining_len = data_len

        while remaining_len > 0 and payload_pos < self._buffer_len:
            data_id = self._buffer[payload_pos]
            data_type_len = self._buffer[payload_pos + 1]

            if data_id in self.DATA_IDS:
                name, expected_len, factor = self.DATA_IDS[data_id]
                if data_type_len == expected_len:
                    payload = self._buffer[payload_pos + 2: payload_pos + 2 + data_type_len]
                    self._parse_payload(name, payload, factor, result)
                    payload_pos += 2 + data_type_len
                    remaining_len -= 2 + data_type_len
                else:
                    payload_pos += 1
                    remaining_len -= 1
            else:
                payload_pos += 1
                remaining_len -= 1

        self._clear_data(pos + frame_len)
        return result

    def _find_header(self) -> int:
        """在缓冲区中查找帧头位置"""
        for pos in range(self._buffer_len - 1):
            if self._buffer[pos] == self.YIS_HEADER_1ST and self._buffer[pos + 1] == self.YIS_HEADER_2ND:
                return pos
        return None

    def _verify_checksum(self, pos: int, data_len: int) -> bool:
        """验证校验和"""
        crc_len = self._crc_calc_len(data_len)
        crc_data = self._buffer[pos + self.CRC_CALC_START_POS: pos + self.CRC_CALC_START_POS + crc_len]
        calculated = self._calc_checksum(crc_data, crc_len)

        crc_pos = pos + self._protocol_crc_data_pos(data_len)
        received = self._buffer[crc_pos] | (self._buffer[crc_pos + 1] << 8)

        return calculated == received

    def _parse_payload(self, name: str, payload: bytes, factor: float, result: Dict):
        """根据数据类型解析有效载荷"""
        if name == 'sensor_temp':
            result['sensor_temp'] = self._get_int16_le(payload) * factor
        elif name == 'acc':
            result['acc_x'] = self._get_int32_le(payload) * factor
            result['acc_y'] = self._get_int32_le(payload[4:8]) * factor
            result['acc_z'] = self._get_int32_le(payload[8:12]) * factor
        elif name == 'gyro':
            result['gyro_x'] = self._get_int32_le(payload) * factor
            result['gyro_y'] = self._get_int32_le(payload[4:8]) * factor
            result['gyro_z'] = self._get_int32_le(payload[8:12]) * factor
        elif name == 'euler':
            result['roll'] = self._get_int32_le(payload[4:8]) * factor  # 注意: roll和pitch顺序可能相反
            result['pitch'] = self._get_int32_le(payload) * factor
            result['yaw'] = self._get_int32_le(payload[8:12]) * factor
        elif name == 'quaternion':
            result['q0'] = self._get_int32_le(payload) * factor
            result['q1'] = self._get_int32_le(payload[4:8]) * factor
            result['q2'] = self._get_int32_le(payload[8:12]) * factor
            result['q3'] = self._get_int32_le(payload[12:16]) * factor
        # 其他数据类型的解析...

    def _clear_data(self, clr_len: int):
        """清除已处理的数据"""
        if clr_len <= 0:
            return

        if clr_len >= self._buffer_len:
            self._buffer_len = 0
        else:
            self._buffer[:self._buffer_len - clr_len] = self._buffer[clr_len:self._buffer_len]
            self._buffer_len -= clr_len

    @staticmethod
    def _crc_calc_len(payload_len: int) -> int:
        return payload_len + 3  # tid(2) + len(1)

    @staticmethod
    def _protocol_crc_data_pos(payload_len: int) -> int:
        return YesenseDecoder.CRC_CALC_START_POS + YesenseDecoder._crc_calc_len(payload_len)

    @staticmethod
    def _calc_checksum(data: bytes, length: int) -> int:
        check_a = 0
        check_b = 0
        for byte in data[:length]:
            check_a = (check_a + byte) % 256
            check_b = (check_b + check_a) % 256
        return (check_b << 8) | check_a

    @staticmethod
    def _get_int16_le(data: bytes) -> int:
        value = data[0] | (data[1] << 8)
        return value - 0x10000 if value & 0x8000 else value

    @staticmethod
    def _get_int32_le(data: bytes) -> int:
        value = data[0] | (data[1] << 8) | (data[2] << 16) | (data[3] << 24)
        return value - 0x100000000 if value & 0x80000000 else value

    @staticmethod
    def open_serial(port: str, baudrate: int = 460800, timeout: float = 0.002) -> serial.Serial:
        """打开串口连接"""
        try:
            ser = serial.Serial(port, baudrate, timeout=timeout)
            if ser.is_open:
                print(f"Successfully opened {port} at {baudrate} baud")
            return ser
        except Exception as e:
            print(f"Failed to open {port}: {str(e)}")
            return None