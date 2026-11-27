# SPDX-License-Identifier: MIT
# Copyright (c) 2026 reelyActive


import bluetooth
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
        boolean: True if connected, False otherwise.
    """
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to WiFi...")
        wlan.connect(WIFI_SSID, WIFI_PASS)

        for _ in range(10):
            if wlan.isconnected():
                break
            time.sleep(1)
    
    if wlan.isconnected():
        print("WiFi connected with IP:", wlan.ifconfig()[0])
        return True
    else:
        print("WiFi Connection Failed")
        return False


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


def create_binary_raddec(tx_addr_type, tx_addr, rssi, rx_addr):
    """
    Converts the given BLE advertisement packet into a binary raddec.

    See: https://github.com/reelyactive/raddec

    Args:
        tx_addr_type (int): The type of advertiser address.
        tx_addr (bytes): The advertiser address.
        rssi (int): The received signal strength (in dBm).
        rx_addr (bytes): The microcontroller's BLE radio address.

    Returns:
        bytes: The binary raddec.
    """
    length = 21 # TODO: make dynamic when appending BLE packet data
    id_type = 0x02 if tx_addr_type == 0x00 else 0x03
    encoded_rssi = rssi - 127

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
    raddec = struct.pack('>BHB6sBBBB6s', 0x10, length, id_type, tx_addr, 0x01,
                         encoded_rssi, 0x01, 0x02, rx_addr)

    # The checksum is the sum of all bytes
    checksum = 0
    for byte in raddec:
        checksum = (checksum + byte) & 0xff

    return raddec + struct.pack('B', checksum)


def scan_callback(event, data):
    """
    Handles a received BLE advertisement, iniating the UDP forwarding.

    Args:
        event (int): The type of Bluetooth event.
        data (tuple): The BLE advertisement data.
    """
    if event == _IRQ_SCAN_RESULT:
        tx_addr_type, tx_addr, adv_type, rssi, adv_data = data

        raddec = create_binary_raddec(tx_addr_type, tx_addr, rssi, rx_addr)
        send_udp_packet(raddec)


# Initialise everything
if connect_wifi():
    ble = bluetooth.BLE()
    ble.active(True)
    rx_addr_type, rx_addr = ble.config('mac')
    ble.irq(scan_callback)
    ble.gap_scan(0, 30000, 30000)
