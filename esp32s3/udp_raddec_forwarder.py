# SPDX-License-Identifier: MIT
# Copyright (c) 2026 reelyActive


import bluetooth
import machine
import network
import socket
import struct
import time


# Configuration
WIFI_SSID = "reelyActive"
WIFI_PASS = "owl-in-one"
DEST_IP = "10.0.50.101"
DEST_PORT = 50001


# Constants
_IRQ_SCAN_RESULT = 5


def connect_wifi():
    """
    Connects the microcontroller to the WiFi network.

    Returns:
        boolean: True if connected.
    """
    wlan = network.WLAN()
    wlan.active(True)
    if not wlan.isconnected():
        print('Connecting to WiFi SSID:', WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASS)
        while not wlan.isconnected():
            machine.idle()
    print('WiFi connected with IP:', wlan.ifconfig()[0])
    return True


def send_udp_packet(message):
    """
    Transmits a UDP packet with the given message.

    Args:
        message (bytes): The binary UDP payload.

    Returns:
        boolean: True if sent, False otherwise.
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(message, (DEST_IP, DEST_PORT))
        sock.close()
        return True
    except Exception as e:
        print("Error sending UDP:", e)
        return False


def create_binary_raddec(tx_addr_type, tx_addr, rssi, rx_addr, adv_type, adv_data):
    """
    Converts the given BLE advertisement packet into a binary raddec.

    See: https://github.com/reelyactive/raddec

    Args:
        tx_addr_type (int): The type of advertiser address.
        tx_addr (bytes): The advertiser address.
        rssi (int): The received signal strength (in dBm).
        rx_addr (bytes): The microcontroller's BLE radio address.

    Returns:
        bytearray: The binary raddec.
    """
    id_type = 0x02 if tx_addr_type == 0x00 else 0x03
    encoded_rssi = rssi - 127
    packet = reconstruct_packet(tx_addr_type, tx_addr, adv_type, adv_data)
    length = 24 + len(packet)
    raddec = bytearray(length)

    # Format String:
    # > : Big Endian
    # B : Unsigned char (1 byte) -> Header
    # H : Unsigned short (2 bytes) -> Length
    # B : Unsigned char (1 byte) -> Transmitter ID type
    # 6s: char[] (6 bytes) -> Transmitter ID
    # B : Unsigned char (1 byte) -> Number of receivers
    # B : Unsigned char (1 byte) -> Average RSSI
    # B : Unsigned char (1 byte) -> Number of decodings
    # B : Unsigned char (1 byte) -> Receiver ID type
    # 6s: char[] (6 bytes) -> Receiver ID
    # B : Unsigned char (1 byte) -> Packets flag
    # B : Unsigned char (1 byte) -> Number of packets
    # B : Unsigned char (1 byte) -> Length of packet
    struct.pack_into('>BHB6sBBBB6sBBB', raddec, 0, 0x10, length, id_type,
                     tx_addr, 0x01, encoded_rssi, 0x01, 0x02, rx_addr, 0xf1,
                     0x01, len(packet))
    raddec[23 : 23 + len(packet)] = packet
    raddec[23 + len(packet)] = 0

    # The checksum is the sum of all bytes
    checksum = 0
    for byte in raddec:
        checksum = (checksum + byte) & 0xff
    raddec[23 + len(packet)] = checksum

    return raddec


def reconstruct_packet(tx_addr_type, tx_addr, adv_type, adv_data):
    """
    Reconstructs a BLE advertisement packet from the given parts.

    Args:
        tx_addr_type (int): The type of advertiser address.
        tx_addr (bytes): The advertiser address.
        adv_type (int): The type of advertisement (per the bluetooth module).
        adv_data (bytes): The advertisement PDU.

    Returns:
        bytearray: The reconstructed packet.
    """
    TYPES_MAP = (0, 1, 6, 2, 4)
    corrected_type = TYPES_MAP[adv_type] if adv_type < len(TYPES_MAP) else 0
    header = (tx_addr_type * 0x4000) + (corrected_type * 0x100) + len(adv_data)
    packet = bytearray(6 + len(adv_data))
    struct.pack_into('>H', packet, 0, header)
    packet[2] = tx_addr[5]
    packet[3] = tx_addr[4]
    packet[4] = tx_addr[3]
    packet[5] = tx_addr[2]
    packet[6] = tx_addr[1]
    packet[7] = tx_addr[0]
    packet[8 : 8 + len(adv_data)] = adv_data

    return packet


def scan_callback(event, data):
    """
    Handles a received BLE advertisement, iniating the UDP forwarding.

    Args:
        event (int): The type of Bluetooth event.
        data (tuple): The BLE advertisement data.
    """
    if event == _IRQ_SCAN_RESULT:
        tx_addr_type, tx_addr, adv_type, rssi, adv_data = data

        raddec = create_binary_raddec(tx_addr_type, tx_addr, rssi, rx_addr, adv_type, adv_data)
        send_udp_packet(raddec)


# Initialise everything
if connect_wifi():
    ble = bluetooth.BLE()
    ble.active(True)
    rx_addr_type, rx_addr = ble.config('mac')
    ble.irq(scan_callback)
    ble.gap_scan(0, 30000, 30000)
