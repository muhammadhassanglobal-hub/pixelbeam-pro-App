#!/usr/bin/env python3
"""
OpenPixel 3D AI Agent v9.9 Ultra + v18.0 Pro Features (Open-Source MIT)
==================================================
Autonomous Python AI Co-Pilot for 3D LED Lighting Design, Image/Video Vision Cloning,
Full-Song DSP Beat Choreography, Self-Updating Software Mutation, Autonomous System
Decision-Making, Hardware Safety Audits, and Direct OPX3 (.bin) / .opx.json Compilation.

Step-by-Step Architecture:
  STEP 1: 3D Volumetric Geometry, Wiring & Dynamic N-Layer / Effect CRUD (+ Add / Delete)
  STEP 2: AI Vision Image & Video Analyzer (OpenCV / Pillow / Multimodal LLM -> Procedural 3D Shader Cloner)
  STEP 3: Full-Song DSP Beat, BPM & Section Analyzer (Kick Onset Autocorrelation -> Beat-Locked Cues)
  STEP 4: Self-Updating Software Engine (Injects Custom UI Buttons, Sliders & Themes into HTML Studio)
  STEP 5: Autonomous System-Aware Decision Brain (Observe -> Analyze -> Decide -> Auto-Fix Hardware & Show)
  STEP 6: Multi-Provider LLM Orchestrator (Gemini Vision / Groq / OpenRouter / Ollama / 100% Offline Engine)

Usage:
  Interactive CLI Agent : python3 openpixel_ai_agent_v9_9_merged_v18_fixed.py
  One-Shot Order/Design : python3 openpixel_ai_agent_v9_9_merged_v18_fixed.py --prompt "40x24 kothi, T-8000A, golden crown 'SHADI MUBARAK'"
  Analyze Image/Video   : python3 openpixel_ai_agent_v9_9_merged_v18_fixed.py --media reference_video.mp4 --autopilot
  Analyze Song Beats    : python3 openpixel_ai_agent_v9_9_merged_v18_fixed.py --wav wedding_song.wav --autopilot
  Self-Update HTML UI   : python3 openpixel_ai_agent_v9_9_merged_v18_fixed.py --mutate-ui "Add '⚡ Strobe Blast' button and Master Speed slider" --html OpenPixel_3D_Studio_v11_AutoModel.html
  Local Studio Bridge   : python3 openpixel_ai_agent_v9_9_merged_v18_fixed.py --server --port 8765
"""

import argparse
import base64
import csv
import io
import json
import time
import math
import os
import re
import socket
import struct
import sys
import urllib.error
import urllib.request
import wave
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, List, Optional, Tuple

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False


# ==============================================================================
# STEP 1: HARDWARE PROFILES, 3D GEOMETRY & DYNAMIC LAYER/EFFECT CRUD
# ==============================================================================

CTRL_PROFILES: Dict[str, Dict[str, Any]] = {
    "t8000a":  {"name": "T-8000A",    "ic": "WS2811",  "order": "BRG", "maxPort": 1024, "volts": 12, "ports": 8},
    "k8000c":  {"name": "K-8000C",    "ic": "WS2811",  "order": "RGB", "maxPort": 1024, "volts": 12, "ports": 8},
    "t1000s":  {"name": "T-1000S",    "ic": "WS2811",  "order": "RGB", "maxPort": 2048, "volts": 5,  "ports": 1},
    "h802":    {"name": "H802",       "ic": "UCS1903", "order": "BRG", "maxPort": 1024, "volts": 12, "ports": 4},
    "esp32":   {"name": "ESP32/WLED", "ic": "WS2812B", "order": "GRB", "maxPort": 600,  "volts": 5,  "ports": 8},
    "arduino": {"name": "Arduino",    "ic": "WS2812B", "order": "GRB", "maxPort": 512,  "volts": 5,  "ports": 1},
    "sp107e":  {"name": "SP107E",     "ic": "WS2812B", "order": "GRB", "maxPort": 960,  "volts": 5,  "ports": 1},
    "custom":  {"name": "Custom",     "ic": "WS2811",  "order": "RGB", "maxPort": 1024, "volts": 5,  "ports": 8},
}

ORDER_MAP = {"RGB": 0, "GRB": 1, "BRG": 2, "RBG": 3, "GBR": 4, "BGR": 5}


def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = (hex_str or "#ffffff").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        n = int(h, 16)
        return ((n >> 16) & 255, (n >> 8) & 255, n & 255)
    except ValueError:
        return (255, 255, 255)


def rgb_to_hex(r: float, g: float, b: float) -> str:
    return "#{:02x}{:02x}{:02x}".format(
        max(0, min(255, int(round(r)))),
        max(0, min(255, int(round(g)))),
        max(0, min(255, int(round(b)))),
    )


def hsl_to_rgb(h: float, s: float, l: float) -> Tuple[int, int, int]:
    h = ((h % 360.0) + 360.0) % 360.0 / 360.0
    if s == 0:
        r = g = b = l
    else:
        q = l * (1.0 + s) if l < 0.5 else l + s - l * s
        p = 2.0 * l - q

        def hue2rgb(t: float) -> float:
            if t < 0:
                t += 1.0
            if t > 1:
                t -= 1.0
            if t < 1 / 6:
                return p + (q - p) * 6.0 * t
            if t < 1 / 2:
                return q
            if t < 2 / 3:
                return p + (q - p) * (2 / 3 - t) * 6.0
            return p

        r = hue2rgb(h + 1 / 3)
        g = hue2rgb(h)
        b = hue2rgb(h - 1 / 3)
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


@dataclass
class LEDNode:
    idx: int
    gx: int
    gy: int
    gz: int
    uvx: int
    uvy: int
    u: float
    v: float
    x: float
    y: float
    z: float
    active: int = 1
    port: int = 1
    port_idx: int = 0
    wire_order: int = 0


def build_3d_fixture(fixture_type: str, dim_x: int, dim_y: int, dim_z: int = 1,
                     cut_windows: bool = False) -> Tuple[List[LEDNode], int, int]:
    is_cube = (fixture_type == "cube3d")
    dim_x = max(4, min(24 if is_cube else 120, int(dim_x)))
    dim_y = max(4, min(24 if is_cube else 120, int(dim_y)))
    dim_z = max(2, min(24, int(dim_z))) if is_cube else 1

    leds: List[LEDNode] = []
    idx = 0

    if is_cube:
        uv_w = dim_x * dim_z
        uv_h = dim_y
        for z in range(dim_z):
            for y in range(dim_y):
                for x in range(dim_x):
                    nx = ((x / (dim_x - 1)) * 2.0 - 1.0) if dim_x > 1 else 0.0
                    ny = (1.0 - (y / (dim_y - 1)) * 2.0) if dim_y > 1 else 0.0
                    nz = ((z / (dim_z - 1)) * 2.0 - 1.0) if dim_z > 1 else 0.0
                    uvx = z * dim_x + x
                    uvy = y
                    leds.append(LEDNode(
                        idx=idx, gx=x, gy=y, gz=z, uvx=uvx, uvy=uvy,
                        u=uvx / max(1, uv_w - 1), v=uvy / max(1, uv_h - 1),
                        x=nx * 0.92, y=ny * 0.92, z=nz * 0.92
                    ))
                    idx += 1
    else:
        uv_w = dim_x
        uv_h = dim_y
        aspect = dim_x / dim_y
        wall_w = min(1.35, 0.88 * math.sqrt(aspect))
        wall_h = wall_w / aspect

        for y in range(dim_y):
            for x in range(dim_x):
                u = (x / (dim_x - 1)) if dim_x > 1 else 0.5
                v = (y / (dim_y - 1)) if dim_y > 1 else 0.5
                px = py = pz = 0.0

                if fixture_type == "billboard3d":
                    if u <= 0.5:
                        k = u / 0.5
                        px, pz = -1.18 + k * 1.18, -0.42 + k * 0.88
                    else:
                        k = (u - 0.5) / 0.5
                        px, pz = k * 1.18, 0.46 - k * 0.88
                    py = (0.5 - v) * 1.42
                elif fixture_type == "megatree":
                    ang = (x / dim_x) * math.pi * 2.0
                    rad = 0.08 + v * 0.88
                    px, pz, py = math.cos(ang) * rad, math.sin(ang) * rad, 1.05 - v * 2.05
                elif fixture_type == "cylinder":
                    ang = (x / dim_x) * math.pi * 2.0
                    rad = 0.82
                    px, pz, py = math.cos(ang) * rad, math.sin(ang) * rad, 0.95 - v * 1.9
                elif fixture_type == "sphere":
                    phi = (0.08 + v * 0.84) * math.pi
                    theta = (x / dim_x) * math.pi * 2.0
                    rad = 0.96
                    px = rad * math.sin(phi) * math.cos(theta)
                    py = rad * math.cos(phi)
                    pz = rad * math.sin(phi) * math.sin(theta)
                elif fixture_type == "chandelier":
                    ang = (x / dim_x) * math.pi * 2.0 + v * 1.4
                    rad = 0.92 * (1.0 - v * 0.62) + math.sin(v * math.pi * 3.0) * 0.08
                    px, pz, py = math.cos(ang) * rad, math.sin(ang) * rad, 1.0 - v * 1.95
                elif fixture_type == "curvedstage":
                    ang = (u - 0.5) * math.pi * 0.92
                    rad = 1.25
                    px, pz, py = math.sin(ang) * rad, -math.cos(ang) * rad + 0.95, (0.5 - v) * 1.45
                elif fixture_type == "ringhalo":
                    ang = (x / dim_x) * math.pi * 2.0
                    rad = 0.2 + v * 0.88
                    px, pz, py = math.cos(ang) * rad, math.sin(ang) * rad, math.cos(v * math.pi * 2.0) * 0.12
                else:
                    px = (u * 2.0 - 1.0) * wall_w
                    py = (1.0 - v * 2.0) * wall_h
                    pz = 0.0

                active = 1
                if cut_windows and fixture_type == "kothi":
                    if (0.10 <= u <= 0.30 and 0.22 <= v <= 0.55) or \
                       (0.70 <= u <= 0.90 and 0.22 <= v <= 0.55) or \
                       (0.38 <= u <= 0.62 and 0.48 <= v <= 1.00):
                        active = 0

                leds.append(LEDNode(
                    idx=idx, gx=x, gy=y, gz=0, uvx=x, uvy=y,
                    u=u, v=v, x=px, y=py, z=pz, active=active
                ))
                idx += 1

    return leds, uv_w, uv_h


def apply_physical_wiring(leds: List[LEDNode], fixture_type: str, dim_x: int, dim_y: int, dim_z: int,
                          wiring: str, start_corner: str, max_port: int,
                          balance_ports: bool = False, controller_ports: int = 8) -> List[LEDNode]:
    is_cube = (fixture_type == "cube3d")
    uv_w = dim_x * dim_z if is_cube else dim_x
    ordered: List[Tuple[int, LEDNode]] = []

    for l in leds:
        if not l.active:
            l.wire_order = -1
            l.port = 0
            l.port_idx = 0
            continue

        wx, wy, wz = l.gx, l.gy, l.gz
        if start_corner in ("tr", "br"):
            wx = dim_x - 1 - wx
        if start_corner in ("bl", "br"):
            wy = dim_y - 1 - wy

        if is_cube and wiring == "3d-snake":
            layer_size = dim_x * dim_y
            rev_y = (dim_y - 1 - wy) if (wz % 2 == 1) else wy
            rev_x = (dim_x - 1 - wx) if (rev_y % 2 == 1) else wx
            key = wz * layer_size + rev_y * dim_x + rev_x
        elif wiring == "s-vert":
            ux = l.uvx if is_cube else wx
            key = ux * dim_y + (wy if ux % 2 == 0 else (dim_y - 1 - wy))
        elif wiring == "z-vert":
            ux = l.uvx if is_cube else wx
            key = ux * dim_y + wy
        elif wiring == "s-horiz":
            ux = l.uvx if is_cube else wx
            key = wy * uv_w + (ux if wy % 2 == 0 else (uv_w - 1 - ux))
        else:
            ux = l.uvx if is_cube else wx
            key = wy * uv_w + ux

        ordered.append((key, l))

    ordered.sort(key=lambda item: item[0])
    wired_list = [item[1] for item in ordered]
    max_p = max(16, int(max_port))
    total = len(wired_list)
    min_ports = max(1, math.ceil(total / max_p))
    if balance_ports and total > 0:
        target_ports = min(max(1, controller_ports), max(min_ports, min(controller_ports, math.ceil(total / 500)) if total > 700 else min_ports))
        per_port = max(1, math.ceil(total / max(1, target_ports)))
    else:
        per_port = max_p

    for i, l in enumerate(wired_list):
        l.wire_order = i
        l.port = (i // per_port) + 1
        l.port_idx = i % per_port

    return wired_list


def order_channels(r: int, g: int, b: int, order: str) -> Tuple[int, int, int]:
    if order == "GRB":
        return (g, r, b)
    if order == "BRG":
        return (b, r, g)
    if order == "RBG":
        return (r, b, g)
    if order == "GBR":
        return (g, b, r)
    if order == "BGR":
        return (b, g, r)
    return (r, g, b)


class LiveUdpStreamer:
    """Real-time UDP DDP (Port 4048) & Art-Net DMX (Port 6454) streamer (merged from v18)."""

    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.seq = 1

    def send_ddp(self, target_ip: str, rgb_bytes: bytes, port: int = 4048) -> int:
        offset, packets = 0, 0
        while offset < len(rgb_bytes):
            end = min(len(rgb_bytes), offset + 1440)
            flags = 0x41 if end >= len(rgb_bytes) else 0x40
            hdr = struct.pack("!BBBB", flags, self.seq & 0x0F, 1, 1) + struct.pack("!IH", offset, end - offset)
            self.sock.sendto(hdr + rgb_bytes[offset:end], (target_ip, port))
            offset = end
            packets += 1
        self.seq = (self.seq % 15) + 1
        return packets

    def send_artnet(self, target_ip: str, rgb_bytes: bytes, start_universe: int = 0, port: int = 6454) -> int:
        offset, univ, packets = 0, start_universe, 0
        while offset < len(rgb_bytes):
            chunk = rgb_bytes[offset:offset + 510]
            if len(chunk) % 2 == 1:
                chunk += b"\x00"
            hdr = (
                b"Art-Net\x00"
                + struct.pack("<H", 0x5000)
                + struct.pack(">H", 14)
                + struct.pack("<BBH", self.seq & 0xFF, 0, univ)
                + struct.pack(">H", len(chunk))
            )
            self.sock.sendto(hdr + chunk, (target_ip, port))
            offset += 510
            univ += 1
            packets += 1
        self.seq = (self.seq + 1) & 0xFF
        return packets


# ==============================================================================
# 3D VOLUMETRIC SHADER RENDERER (WITH CROWN3D, TORNADO3D, CRYSTAL3D & BEAT-LOCK)
# ==============================================================================

def render_frame_rgb(wired_list: List[LEDNode], shader_type: str, t: float,
                     speed: float, zoom: float, palette: str,
                     col1: str, col2: str, bass: float = 0.0) -> List[Tuple[int, int, int]]:
    c1 = hex_to_rgb(col1)
    c2 = hex_to_rgb(col2)
    boost = 1.0 + bass * 0.6
    ct, st = math.cos(t * 1.1 * speed), math.sin(t * 1.1 * speed)

    def eval_pal(v: float, hue_shift: float) -> Tuple[float, float, float]:
        v = max(0.0, min(1.0, v))
        if palette == "rainbow":
            return hsl_to_rgb((hue_shift + v * 160.0) % 360.0, 1.0, 0.52)
        if palette == "fire":
            return (min(255.0, v * 360.0), max(0.0, (v - 0.2) * 280.0), max(0.0, (v - 0.65) * 240.0))
        if palette == "cyber":
            k = math.sin(hue_shift * 0.04 + v * 3.0) * 0.5 + 0.5
            return (k * 240.0 + (1.0 - k) * 10.0, (1.0 - k) * 230.0 + k * 25.0, 255.0)
        return (
            c1[0] * v + c2[0] * (1.0 - v),
            c1[1] * v + c2[1] * (1.0 - v),
            c1[2] * v + c2[2] * (1.0 - v),
        )

    out: List[Tuple[int, int, int]] = []
    for l in wired_list:
        x, y, z = l.x, l.y, l.z
        r = g = b = 0.0

        if shader_type == "horse3d":
            phase = t * 8.5 * speed
            hx = ((t * 0.58 * speed) % 2.5) - 1.25
            dx = (x - hx) / max(0.45, zoom)
            dy = (y - math.sin(phase) * 0.055) / max(0.45, zoom)
            torso = math.exp(-((dx / 0.33) ** 2 + (dy / 0.15) ** 2) * 2.6)
            neck = math.exp(-(((dx - 0.27) / 0.11) ** 2 + ((dy - 0.20) / 0.18) ** 2) * 3.2)
            head = math.exp(-(((dx - 0.39) / 0.11) ** 2 + ((dy - 0.28) / 0.08) ** 2) * 3.8)
            body = min(1.2, torso + neck + head)
            rim = max(0.0, math.sin(dx * 7.0 - phase * 0.5) * 0.3 + 0.85)
            dust = math.exp(-((dx + 0.45) ** 2 + (dy + 0.25) ** 2) * 5.5) * 0.65
            r = (255.0 * body * rim + 245.0 * dust) * boost
            g = (185.0 * body * rim + 140.0 * dust) * boost
            b = (55.0 * body * rim + 30.0 * dust) * boost

        elif shader_type == "eagle3d":
            wing_y = math.sin(abs(x) * 2.6 - t * 5.0 * speed) * 0.35 * abs(x)
            body = math.exp(-(x * x * 18.0 + (y - 0.05) ** 2 * 9.0))
            wings = (math.exp(-((y - wing_y) * 5.5) ** 2) * (1.0 - abs(x) * 0.45)) if abs(x) < 0.95 else 0.0
            v = min(1.3, body + wings)
            r, g, b = eval_pal(v, t * 60.0 + abs(x) * 120.0)
            r *= v * boost; g *= v * boost; b *= v * boost

        elif shader_type == "dna3d":
            rad = 0.55 * zoom
            twist = y * 3.8 * zoom + t * 2.6 * speed
            sx1, sz1 = math.cos(twist) * rad, math.sin(twist) * rad
            s1 = math.exp(-((x - sx1) ** 2 + (z - sz1) ** 2) * 18.0)
            s2 = math.exp(-((x + sx1) ** 2 + (z + sz1) ** 2) * 18.0)
            r1, g1, b1 = eval_pal(0.95, t * 50.0 + y * 80.0)
            r2, g2, b2 = eval_pal(0.05, t * 50.0 + y * 80.0 + 180.0)
            r, g, b = (r1 * s1 + r2 * s2) * boost, (g1 * s1 + g2 * s2) * boost, (b1 * s1 + b2 * s2) * boost

        elif shader_type == "crown3d":
            ang = math.atan2(z, x) + t * 1.3 * speed
            rad = math.hypot(x, z)
            spikes = 0.22 * abs(math.sin(ang * 2.5))
            rim = math.exp(-((rad - 0.58 * zoom) ** 2) * 28.0) * math.exp(-((y - (-0.15 + spikes)) ** 2) * 18.0)
            band = math.exp(-((rad - 0.56 * zoom) ** 2) * 32.0) * math.exp(-((y + 0.28) ** 2) * 26.0)
            jewel = math.exp(-((rad - 0.58 * zoom) ** 2) * 40.0) * (max(0.0, math.cos(ang * 5.0)) ** 12)
            gold = min(1.4, rim + band)
            r = (255.0 * gold + c2[0] * jewel * 1.4) * boost
            g = (195.0 * gold + c2[1] * jewel * 1.4) * boost
            b = (35.0 * gold + c2[2] * jewel * 1.4) * boost

        elif shader_type == "tornado3d":
            h01 = (y + 1.0) * 0.5
            funnel = (0.14 + h01 * 0.68) * zoom
            dx = x - math.cos(t * 4.5 * speed + y * 3.5) * 0.12 * (1.0 - h01)
            dz = z - math.sin(t * 4.5 * speed + y * 3.5) * 0.12 * (1.0 - h01)
            rad = math.hypot(dx, dz)
            ang = math.atan2(dz, dx)
            shell = math.exp(-((rad - funnel) ** 2) * 26.0)
            streak = 0.55 + 0.45 * math.sin(ang * 4.0 - y * 9.0 + t * 9.0 * speed)
            r, g, b = eval_pal(h01, ang * 57.0 + t * 120.0)
            r, g, b = r * shell * streak * boost, g * shell * streak * boost, b * shell * streak * boost

        elif shader_type == "crystal3d":
            rx, rz = x * ct + z * st, -x * st + z * ct
            oct_d = (abs(rx) + abs(y) + abs(rz)) / max(0.35, zoom)
            shell = math.exp(-((oct_d - (0.65 + 0.22 * math.sin(t * 3.2 * speed))) ** 2) * 28.0)
            r, g, b = eval_pal(oct_d * 0.7, t * 65.0 + oct_d * 140.0)
            r, g, b = r * shell * 1.2 * boost, g * shell * 1.2 * boost, b * shell * 1.2 * boost

        elif shader_type == "vortex3d":
            ang = math.atan2(y, x)
            dist = math.hypot(x, y)
            sw = math.sin(ang * 3.0 + dist * 7.0 * zoom - t * 5.0 * speed + z * 4.0 * zoom) * 0.5 + 0.5
            fade = math.sin(z * 3.5 - t * 4.0 * speed) * 0.35 + 0.65
            r, g, b = eval_pal(sw, ang * 57.0 + t * 80.0)
            r *= fade * boost; g *= fade * boost; b *= fade * boost

        elif shader_type == "rings3d":
            rx, rz = x * ct + z * st, -x * st + z * ct
            g1 = math.exp(-math.hypot(math.hypot(rx + 0.28, y) - 0.48 * zoom, rz) * 16.0)
            g2 = math.exp(-math.hypot(math.hypot(rx - 0.28, rz) - 0.48 * zoom, y) * 16.0)
            r, g, b = (255.0 * g1 + 250.0 * g2) * boost, (205.0 * g1 + 150.0 * g2) * boost, (45.0 * g1 + 25.0 * g2) * boost

        elif shader_type == "aurora3d":
            curtain = math.sin(x * 2.8 * zoom + t * 1.4 * speed + math.sin(z * 2.5 - t * speed))
            band = math.exp(-((z - curtain * 0.55) ** 2) * 9.0) * (0.55 + 0.45 * math.sin(y * 3.5 + t * 2.0 * speed))
            ar, ag, ab = hsl_to_rgb((155.0 + y * 70.0 + x * 45.0 + t * 25.0) % 360.0, 0.95, 0.52)
            r, g, b = ar * band * boost, ag * band * boost, ab * band * boost

        elif shader_type == "galaxy3d":
            rad = math.hypot(x, z)
            ang = math.atan2(z, x)
            arm = math.sin(ang * 3.0 + rad * 6.5 * zoom - t * 2.8 * speed) * 0.5 + 0.5
            disk = math.exp(-(y * y * 8.0) / max(0.15, zoom * zoom))
            core = math.exp(-(x * x + y * y + z * z) * 9.0)
            inten = min(1.0, arm * disk * 1.15 + core * 1.2) * boost
            gr, gg, gb = eval_pal(rad, ang * 57.0 + t * 45.0)
            r, g, b = gr * inten + core * 255.0, gg * inten + core * 220.0, gb * inten + core * 160.0

        else:  # shockwave3d default
            d = math.hypot(x, y, z)
            w1 = max(0.0, math.sin(d * 8.0 * zoom - t * 5.2 * speed)) ** 4
            w2 = max(0.0, math.sin(d * 5.0 * zoom - t * 3.4 * speed + 1.5)) ** 5
            energy = min(1.0, w1 + w2 * 0.8) * boost
            r, g, b = eval_pal(w1, d * 180.0 - t * 120.0)
            r *= energy; g *= energy; b *= energy

        out.append((int(max(0, min(255, r))), int(max(0, min(255, g))), int(max(0, min(255, b)))))
    return out


# ==============================================================================
# STEPS 2–5: AUTONOMOUS AGENT TOOLS (VISION, BEAT-DSP, SELF-UPDATER, SYSTEM BRAIN)
# ==============================================================================

class OpenPixelAgentTools:
    """v9.9 Autonomous Engineering, Vision, Beat-DSP, UI Self-Updater & System Decision Tools."""

    def __init__(self):
        self.udp = LiveUdpStreamer()
        self.state: Dict[str, Any] = {
            "client_name": "Walk-In Client",
            "fixture": {"type": "kothi", "dimX": 40, "dimY": 24, "dimZ": 1, "cutWindows": True},
            "ctrl": {
                "profile": "t8000a", "ic": "WS2811", "order": "BRG",
                "maxPort": 1024, "volts": 12, "gamma": 2.2, "wiring": "s-vert", "startCorner": "tl", "balancePorts": True,
            },
            "layers": [
                {"id": 1, "name": "Layer 1 (BG)",  "visible": True,  "solo": False, "source": "3d",   "blend": "source-over", "opacity": 100, "audioMode": "bass-bright"},
                {"id": 2, "name": "Layer 2 (Mid)", "visible": False, "solo": False, "source": "code", "blend": "screen",      "opacity": 85,  "audioMode": "off"},
                {"id": 3, "name": "Layer 3 (FG)",  "visible": True,  "solo": False, "source": "text", "blend": "screen",      "opacity": 100, "audioMode": "beat-flash"},
            ],
            "design": {
                "theme": "Royal Wedding Golden Show",
                "shader3d": "shockwave3d",
                "fx2d": "fireworks",
                "palette": "fire",
                "col1": "#f59e0b",
                "col2": "#ec4899",
                "speed": 1.3,
                "zoom": 1.1,
                "bannerText": "SHADI MUBARAK • خوش آمدید",
                "customJsShader": "",
                "useCodeAsPrimary": False,
            },
            "ui_mutations": [],
            "playlist": [],
            "vision_analysis": {},
            "song_analysis": {},
            "decisions": [],
            "audit": {},
            "quote": {},
        }

    # --- STEP 1 CRUD: Dynamic Add / Delete for Layers, Effects, Presets ---
    def tool_manage_layers_and_effects(self, action: str, target: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Adds (+) or Deletes (-) layers, playlist cues, or UI controls dynamically."""
        payload = payload or {}
        layers = self.state["layers"]
        if target == "layer":
            if action == "add":
                n = len(layers) + 1
                new_layer = {
                    "id": n,
                    "name": payload.get("name", f"Layer {n}"),
                    "visible": True,
                    "solo": False,
                    "source": payload.get("source", "effects"),
                    "blend": payload.get("blend", "screen"),
                    "opacity": int(payload.get("opacity", 90)),
                    "audioMode": payload.get("audioMode", "bass-bright"),
                }
                layers.append(new_layer)
                return {"status": "layer_added", "count": len(layers), "layer": new_layer}
            elif action == "delete" and len(layers) > 1:
                idx = int(payload.get("index", len(layers) - 1))
                removed = layers.pop(max(0, min(len(layers) - 1, idx)))
                return {"status": "layer_deleted", "count": len(layers), "removed": removed}
        elif target == "playlist":
            if action == "add":
                self.state["playlist"].append(payload)
            elif action == "delete" and self.state["playlist"]:
                self.state["playlist"].pop()
        return {"status": "ok", "layers": len(layers), "playlist": len(self.state["playlist"])}

    # --- STEP 2: AI VISION IMAGE & VIDEO ANALYZER & CLONER ---
    def tool_analyze_visual_media(self, media_path: str) -> Dict[str, Any]:
        """Analyzes an image or video (.png/.jpg/.mp4/.webm) to extract palette, motion & synthesize a 3D shader."""
        frames_rgb: List[Any] = []
        jpeg_b64: str = ""

        if os.path.isfile(media_path):
            ext = os.path.splitext(media_path)[1].lower()
            if ext in (".mp4", ".webm", ".avi", ".mov") and HAS_CV2:
                cap = cv2.VideoCapture(media_path)
                total = max(1, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
                for frac in (0.12, 0.3, 0.48, 0.66, 0.84):
                    cap.set(cv2.CAP_PROP_POS_FRAMES, min(total - 1, int(total * frac)))
                    ok, bgr = cap.read()
                    if ok and bgr is not None:
                        small = cv2.resize(bgr, (64, 64))
                        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                        frames_rgb.append(rgb)
                        if not jpeg_b64:
                            ok_jpg, buf = cv2.imencode(".jpg", cv2.resize(bgr, (160, 96)))
                            if ok_jpg:
                                jpeg_b64 = base64.b64encode(buf.tobytes()).decode("ascii")
                cap.release()
            elif HAS_PIL:
                with Image.open(media_path) as im:
                    im_rgb = im.convert("RGB").resize((64, 64))
                    if HAS_NUMPY:
                        frames_rgb.append(np.array(im_rgb, dtype=np.float32))
                    bio = io.BytesIO()
                    im.convert("RGB").resize((160, 96)).save(bio, format="JPEG", quality=85)
                    jpeg_b64 = base64.b64encode(bio.getvalue()).decode("ascii")

        # Synthesize demo neon spiral frames if no external file or libraries unavailable
        if not frames_rgb and HAS_NUMPY:
            for f_i in range(4):
                arr = np.zeros((64, 64, 3), dtype=np.float32)
                for y in range(64):
                    for x in range(64):
                        nx, ny = (x / 31.5) - 1.0, (y / 31.5) - 1.0
                        rad = math.hypot(nx, ny)
                        ang = math.atan2(ny, nx)
                        v = math.sin(ang * 4.0 + rad * 7.0 - f_i * 0.8) * 0.5 + 0.5
                        arr[y, x] = [245 * v, 158 * v + 100 * (1 - v), 11 * v + 212 * (1 - v)]
                frames_rgb.append(arr)

        # Compute dominant 4-color palette, spatial gradients & temporal flow
        palette_hex = ["#f59e0b", "#06b6d4", "#ec4899", "#a855f7"]
        pattern = "radial_shockwave"
        sparkle_ratio = 0.22
        est_bpm = 126
        speed = 1.25

        if frames_rgb and HAS_NUMPY:
            stack = np.array(frames_rgb, dtype=np.float32)  # (F, 64, 64, 3)
            lum = 0.299 * stack[..., 0] + 0.587 * stack[..., 1] + 0.114 * stack[..., 2]
            gx = np.abs(lum[:, :, 2:] - lum[:, :, :-2]).mean()
            gy = np.abs(lum[:, 2:, :] - lum[:, :-2, :]).mean()
            sparkle_ratio = float(np.clip((np.abs(lum[:, :, 2:] - lum[:, :, :-2]) > 75).mean() * 8.0, 0.05, 0.95))

            if len(frames_rgb) > 1:
                temp_diff = float(np.abs(lum[1:] - lum[:-1]).mean())
                est_bpm = int(max(88, min(168, round(98 + temp_diff * 1.25))))
                speed = round(float(np.clip(0.85 + temp_diff / 36.0, 0.75, 2.3)), 2)

            if gx > gy * 1.22:
                pattern = "vertical_cascade"
            elif gy > gx * 1.22:
                pattern = "horizontal_aurora"
            else:
                pattern = "spiral_vortex" if len(frames_rgb) > 1 else "radial_shockwave"

            # Quantized color histogram for top 4 vibrant colors
            flat = stack.reshape(-1, 3)
            bright = flat[flat.mean(axis=1) > 32]
            if len(bright) > 0:
                quant = (bright.astype(np.int32) // 32) * 32 + 16
                uniq, counts = np.unique(quant, axis=0, return_counts=True)
                order_idx = np.argsort(-counts)
                chosen: List[Tuple[int, int, int]] = []
                for idx in order_idx:
                    cand = tuple(int(v) for v in uniq[idx])
                    if all(math.dist(cand, prev) >= 46 for prev in chosen):
                        chosen.append(cand)
                    if len(chosen) >= 4:
                        break
                if chosen:
                    while len(chosen) < 4:
                        chosen.append((245, 158, 11))
                    palette_hex = [rgb_to_hex(*c) for c in chosen]

        c0, c1, c2, c3 = [hex_to_rgb(h) for h in palette_hex]
        label = os.path.basename(media_path) if media_path else "Vision_Reference"
        cloned_shader = (
            f"// 👁️ AI Vision Cloned 3D Shader from {label} ({pattern}, ~{est_bpm} BPM)\n"
            f"function render3D(x, y, z, t, audio, params) {{\n"
            f"  const spd = params.p1 * {speed};\n"
            f"  const sc = params.p2;\n"
            f"  const rad = Math.hypot(x, y, z * 0.85);\n"
            f"  const ang = Math.atan2(y, x);\n"
            f"  const w1 = {'Math.sin(ang * 4 + rad * 7.5 * sc - t * 4.5 * spd) * 0.5 + 0.5' if pattern == 'spiral_vortex' else 'Math.pow(Math.max(0, Math.sin(rad * 8.5 * sc - t * 4.8 * spd)), 3)'};\n"
            f"  const boost = 0.82 + (audio.bass || 0) * 0.65;\n"
            f"  return [\n"
            f"    ({c0[0]} * w1 + {c1[0]} * (1 - w1) + {c2[0]} * 0.25) * boost,\n"
            f"    ({c0[1]} * w1 + {c1[1]} * (1 - w1) + {c2[1]} * 0.25) * boost,\n"
            f"    ({c0[2]} * w1 + {c1[2]} * (1 - w1) + {c2[2]} * 0.25) * boost\n"
            f"  ];\n"
            f"}}"
        )

        shader_map = {
            "spiral_vortex": "vortex3d",
            "vertical_cascade": "tornado3d",
            "horizontal_aurora": "aurora3d",
            "radial_shockwave": "shockwave3d",
        }
        des = self.state["design"]
        des.update({
            "theme": f"Vision Clone: {label}",
            "shader3d": shader_map.get(pattern, "shockwave3d"),
            "col1": palette_hex[0],
            "col2": palette_hex[1],
            "speed": speed,
            "customJsShader": cloned_shader,
            "useCodeAsPrimary": True,
        })
        self.state["layers"][0].update({"visible": True, "source": "code", "opacity": 100})
        self.state["layers"][1].update({"visible": True, "source": "3d", "blend": "screen", "opacity": 60})

        sig = {
            "source": label,
            "palette_hex": palette_hex,
            "pattern": pattern,
            "sparkle_ratio": round(sparkle_ratio, 2),
            "estimated_bpm": est_bpm,
            "speed": speed,
            "jpeg_b64": jpeg_b64,
        }
        self.state["vision_analysis"] = sig
        return sig

    # --- STEP 3: FULL-SONG DSP BEAT, BPM & ZERO-DUPLICATE TIMELINE AUTO-CHOREOGRAPHER ---
    UNIQUE_3D_BEAT_TEMPLATES = [
        ("shockwave_rings", "Pulse Shockwave Rings", "DROP", "const r=Math.hypot(x,y,z);const v=Math.exp(-Math.pow(r-(phase*1.15),2)*28)*(0.65+kick*1.1);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("dna_helix_vortex", "Helix DNA Vortex", "GROOVE", "const ang=Math.atan2(z,x);const tw=y*4.5+t*beatHz*3.14;const s1=Math.exp(-Math.pow(Math.sin(ang-tw),2)*14);const s2=Math.exp(-Math.pow(Math.sin(ang-tw+3.14),2)*14);const k=0.5+kick*0.9;return [(c1[0]*s1+c2[0]*s2)*k,(c1[1]*s1+c2[1]*s2)*k,(c1[2]*s1+c2[2]*s2)*k];"),
        ("cyber_laser_blades", "Cyber Laser Blades", "DROP", "const ang=Math.atan2(z,x)+t*beatHz*2.2;const b=Math.pow(Math.max(0,Math.cos(ang*4+y*2.5)),8)*(0.5+kick);return [c1[0]*b+c2[0]*b*0.3,c1[1]*b+c2[1]*b*0.3,c1[2]*b+c2[2]*b*0.3];"),
        ("waterfall_drops", "Beat Waterfall Cascade", "INTRO", "const h=Math.abs(Math.sin(Math.round(x*10)*12.9+Math.round(z*10)*78.2+seed)*43758.5)%1;const dy=1-((t*beatHz*(0.6+h*0.8)+h)%2);const v=Math.exp(-Math.pow(y-dy,2)*24)*(0.65+kick*0.8);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("aurora_silk_ribbon", "3D Aurora Silk Wave", "INTRO", "const w=Math.sin(x*3.2+t*beatHz*1.4)*0.45+Math.cos(z*2.8-t*beatHz)*0.35;const v=Math.exp(-Math.pow(y-w,2)*14)*(0.6+kick*0.7);return [c1[0]*v,c1[1]*v,c2[2]*v];"),
        ("tornado_funnel", "Beat Tornado Funnel", "BUILD", "const r=Math.hypot(x,z);const tr=0.15+(y+1)*0.38;const sp=Math.pow(0.5+0.5*Math.cos((Math.atan2(z,x)+y*5-t*beatHz*4)*2),3);const v=Math.exp(-Math.pow(r-tr,2)*22)*(0.4+sp)*(0.6+kick*0.9);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("starburst_fireworks", "Beat Starburst Fireworks", "DROP", "const r=Math.hypot(x,y,z);const sh=Math.exp(-Math.pow(r-phase*1.15,2)*35);const v=sh*(0.6+kick*0.95);return [c1[0]*v+c2[0]*sh*0.5,c1[1]*v+c2[1]*sh*0.5,c1[2]*v+c2[2]*sh*0.5];"),
        ("plasma_interference", "3D Plasma Interference", "GROOVE", "const p=Math.sin(x*4+t*beatHz*2)+Math.sin(y*4-t*beatHz*1.5)+Math.sin(z*4+t*beatHz*1.8);const n=0.5+0.5*Math.sin(p+seed);const k=0.45+kick*0.85;return [(c1[0]*n+c2[0]*(1-n))*k,(c1[1]*n+c2[1]*(1-n))*k,(c1[2]*n+c2[2]*(1-n))*k];"),
        ("royal_crown_pillars", "Royal Crown Pillars", "BUILD", "const pk=0.25+0.55*Math.pow(0.5+0.5*Math.cos((Math.atan2(z,x)+t*beatHz*0.8)*5),2)*(0.65+kick*0.7);const rim=Math.exp(-Math.pow(Math.hypot(x,z)-0.65,2)*18);const v=rim*(y<pk?1:0.1)*(0.6+kick*0.7);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("galaxy_spiral_arms", "Cosmic Galaxy Arms", "OUTRO", "const r=Math.hypot(x,z);const arm=Math.pow(0.5+0.5*Math.cos((Math.atan2(z,x)-r*5+t*beatHz*1.7)*3),4);const v=arm*Math.exp(-y*y*10)*(0.6+kick*0.8);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("diamond_crystal_lattice", "Diamond Crystal Pulse", "GROOVE", "const d=Math.abs(x)+Math.abs(y)+Math.abs(z);const v=Math.exp(-Math.pow(d-(0.6+0.6*Math.sin(phase*3.14)),2)*22)*(0.55+kick*0.95);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("matrix_digital_rain", "Beat Matrix Rain", "GROOVE", "const h=Math.abs(Math.sin(Math.floor((x+1)*6)*37+Math.floor((z+1)*6)*91+seed)*1000)%1;const hd=1-((t*beatHz*(0.7+h*0.7)+h*2)%2.2);const d=y-hd;const v=(d>=0&&d<0.75?Math.exp(-d*3.5):0)*(0.6+kick*0.8);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("orbital_gyro_rings", "Orbital Gyro Rings", "BUILD", "const a=t*beatHz*2.1;const y1=y*Math.cos(a)-z*Math.sin(a),z1=y*Math.sin(a)+z*Math.cos(a);const r1=Math.exp(-Math.pow(Math.hypot(x,y1)-0.72,2)*32)*Math.exp(-z1*z1*22)*(0.65+kick);return [c1[0]*r1,c1[1]*r1,c1[2]*r1];"),
        ("eq_spectrum_towers", "3D Beat EQ Towers", "DROP", "const topY=-0.9+Math.min(1.85,0.4+kick*1.4);const lit=y<=topY?1:0;const m=Math.max(0,Math.min(1,(y+1)*0.5));return [(c1[0]*(1-m)+c2[0]*m)*lit,(c1[1]*(1-m)+c2[1]*m)*lit,(c1[2]*(1-m)+c2[2]*m)*lit];"),
        ("hyper_tunnel_warp", "Hyper Warp Tunnel", "DROP", "const r=Math.hypot(x,y);const s=Math.pow(0.5+0.5*Math.sin(z*7.5-t*beatHz*6.28+r*4),3);const v=Math.exp(-Math.pow(r-0.65,2)*18)*(0.4+s)*(0.6+kick);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("heartbeat_ripple_grid", "Heartbeat Floor Ripple", "GROOVE", "const r=Math.hypot(x,z);const w=Math.sin(r*10-t*beatHz*6.28)*0.35*(0.5+kick*0.9);const v=Math.exp(-Math.pow(y-w,2)*18)*(0.55+kick*0.9);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("prism_kaleidoscope", "Prism 6-Fold Kaleidoscope", "BUILD", "const fold=Math.abs(((Math.atan2(y,x)*3/3.14159)%2)-1);const v=Math.pow(0.5+0.5*Math.sin(fold*9+Math.hypot(x,y)*8-t*beatHz*4+z*3),3)*(0.5+kick);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("lava_magma_blobs", "Buoyant Magma Blobs", "INTRO", "const b1=Math.hypot(x-0.35*Math.sin(t*beatHz*0.9),y-Math.sin(t*beatHz*0.7)*0.6,z);const v=Math.min(1.4,Math.max(0,0.4/(b1+0.12)-0.6))*(0.7+kick*0.8);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("electric_lightning_arcs", "Beat Electric Lightning", "DROP", "const j=Math.sin(y*14+Math.floor(t*beatHz*4)*3.7+seed)*0.25;const b=Math.exp(-Math.pow(x-j,2)*42)*Math.exp(-z*z*16)*(kick*1.3+0.25);return [c1[0]*b+255*b*0.3,c1[1]*b+255*b*0.3,c1[2]*b];"),
        ("butterfly_wing_symmetry", "Butterfly 3D Wings", "OUTRO", "const ax=Math.abs(x);const wz=ax*Math.sin(t*beatHz*3.14)*0.55;const v=Math.exp(-Math.pow(z-wz,2)*24)*Math.exp(-Math.pow(Math.hypot(ax-0.48,y*1.15)-0.36,2)*14)*(0.65+kick*0.9);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("checker_strobe_cube", "Beat Voxel Checker", "DROP", "const p=Math.abs(Math.floor((x+1.2)*2.5)+Math.floor((y+1.2)*2.5)+Math.floor((z+1.2)*2.5)+Math.floor(t*beatHz*2))%2;const v=(p===0?1:0.12)*(0.55+kick);const col=p===0?c1:c2;return [col[0]*v,col[1]*v,col[2]*v];"),
        ("spiral_staircase_wave", "Ascending Spiral Steps", "BUILD", "const a=(Math.atan2(z,x)+3.14159)/6.28318;const sy=((a+t*beatHz*0.5)%1)*2-1;const v=Math.exp(-Math.pow(y-sy,2)*28)*(0.6+kick*0.9);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("comet_orbit_trails", "Dual Comet Trails", "GROOVE", "const a=t*beatHz*3.14;const g1=Math.exp(-Math.hypot(x-0.65*Math.cos(a),y-0.45*Math.sin(a*2),z-0.65*Math.sin(a))*4.5)*(0.7+kick);const g2=Math.exp(-Math.hypot(x+0.65*Math.cos(a),y+0.45*Math.sin(a*2),z+0.65*Math.sin(a))*4.5)*(0.7+kick);return [c1[0]*g1+c2[0]*g2,c1[1]*g1+c2[1]*g2,c1[2]*g1+c2[2]*g2];"),
        ("solar_flare_corona", "Solar Flare Corona", "BUILD", "const r=Math.hypot(x,y,z);const v=Math.exp(-Math.pow(Math.max(0,r-(0.35+kick*0.28)),2)*26);return [c1[0]*v,c1[1]*v,c2[2]*v];"),
        ("neon_crosshair_scanner", "XYZ Laser Scanner", "GROOVE", "const px=Math.exp(-Math.pow(x-Math.sin(t*beatHz*2)*0.85,2)*38);const py=Math.exp(-Math.pow(y-Math.cos(t*beatHz*1.5)*0.85,2)*38);const k=0.65+kick*0.85;return [(c1[0]*px+c2[0]*py)*k,(c1[1]*px+c2[1]*py)*k,(c1[2]*px+c2[2]*py)*k];"),
        ("meteor_shower_diag", "Diagonal Meteor Shower", "OUTRO", "const d=(x+y+z)*0.58;const v=Math.exp(-Math.pow(((d+t*beatHz*1.35)%1.4)-0.7,2)*28)*(0.6+kick*0.85);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("lotus_petal_bloom", "Lotus Petal Bloom", "INTRO", "const r=Math.hypot(x,z);const p=Math.pow(0.5+0.5*Math.cos((Math.atan2(z,x)+t*beatHz*0.7)*6),2);const sy=(r*r*1.2-0.6)+p*0.4;const v=Math.exp(-Math.pow(y-sy,2)*20)*(0.65+kick*0.85);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
        ("quantum_wave_dual", "Quantum Dual Ripples", "OUTRO", "const d1=Math.hypot(x-0.5,y,z-0.3),d2=Math.hypot(x+0.5,y,z+0.3);const v=Math.pow(0.5+0.5*Math.sin(d1*10-t*beatHz*5)*Math.cos(d2*10-t*beatHz*5),2)*(0.55+kick*0.95);return [c1[0]*v,c1[1]*v,c1[2]*v];"),
    ]

    UNIQUE_PALETTES = [
        ("#06b6d4", "#a855f7"), ("#f59e0b", "#f43f5e"), ("#10b981", "#22d3ee"), ("#ec4899", "#3b82f6"),
        ("#fbbf24", "#ef4444"), ("#8b5cf6", "#14b8a6"), ("#38bdf8", "#fde047"), ("#f97316", "#d946ef"),
        ("#2dd4bf", "#6366f1"), ("#fb7185", "#facc15"), ("#34d399", "#818cf8"), ("#60a5fa", "#f472b6"),
    ]

    def tool_choreograph_audio(
        self,
        wav_path: str = "",
        total_duration: int = 60,
        effect_duration_sec: int = 10,
        no_duplicates: bool = True,
        used_keys_history: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Detects exact BPM via kick-onset autocorrelation & builds beat-locked unique cues of exact duration."""
        detected_bpm = 128
        effect_duration_sec = max(2, min(60, int(effect_duration_sec or 10)))
        rms = None
        n_wins = 0

        if wav_path and os.path.isfile(wav_path) and wav_path.lower().endswith(".wav"):
            with wave.open(wav_path, "rb") as wf:
                n_ch = wf.getnchannels()
                sw = wf.getsampwidth()
                sr = wf.getframerate()
                n_frames = wf.getnframes()
                total_duration = max(effect_duration_sec, int(round(n_frames / float(sr))))
                raw = wf.readframes(n_frames)

            if sw == 2 and len(raw) >= 4 and HAS_NUMPY:
                samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                if n_ch > 1:
                    samples = samples[::n_ch]
                win = max(128, int(sr * 0.025))
                n_wins = len(samples) // win
                if n_wins > 4:
                    trimmed = samples[: n_wins * win].reshape(n_wins, win)
                    rms = np.sqrt((trimmed ** 2).mean(axis=1))
                    onset = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
                    win_rate = 1.0 / 0.025
                    best_lag, best_corr = int(round((60.0 / 128.0) * win_rate)), -1.0
                    for lag in range(int((60.0 / 172.0) * win_rate), int((60.0 / 84.0) * win_rate) + 1):
                        if lag < len(onset):
                            c = float(np.dot(onset[:-lag], onset[lag:]))
                            cand = (60.0 * win_rate) / lag
                            if 105 <= cand <= 148:
                                c *= 1.12
                            if c > best_corr:
                                best_corr, best_lag = c, lag
                    detected_bpm = int(max(84, min(176, round((60.0 * win_rate) / best_lag))))

        seg_n = max(1, int(math.ceil(total_duration / float(effect_duration_sec))))
        beat_hz = round(detected_bpm / 60.0, 4)
        used_in_show = set()
        recent_used = set(used_keys_history or [])
        cues: List[Dict[str, Any]] = []
        custom_fx_3d: List[Dict[str, Any]] = []
        max_r = float(rms.max()) if (rms is not None and len(rms) > 0 and float(rms.max()) > 0) else 1.0

        for s in range(seg_n):
            t_start = round(s * effect_duration_sec, 1)
            t_end = round(min(float(total_duration), (s + 1) * effect_duration_sec), 1)
            cue_dur = max(1, int(round(t_end - t_start)))

            if rms is not None and n_wins > 0:
                i0 = int((t_start / max(1.0, float(total_duration))) * n_wins)
                i1 = max(i0 + 1, int((t_end / max(1.0, float(total_duration))) * n_wins))
                e = float(rms[i0:min(n_wins, i1)].mean() / max_r)
            else:
                e = round(0.45 + 0.50 * abs(math.sin((s + 0.5) * 0.85)), 2)

            kind = "INTRO" if (s == 0 and e < 0.62) else ("OUTRO" if (s == seg_n - 1 and e < 0.68) else ("DROP" if e >= 0.72 else ("BUILD" if e >= 0.52 else "GROOVE")))

            candidates = [t for t in self.UNIQUE_3D_BEAT_TEMPLATES if (not no_duplicates or t[0] not in used_in_show)]
            if not candidates:
                candidates = list(self.UNIQUE_3D_BEAT_TEMPLATES)
            fresh_mood = [t for t in candidates if t[2] == kind and t[0] not in recent_used]
            fresh_any = [t for t in candidates if t[0] not in recent_used]
            mood_any = [t for t in candidates if t[2] == kind]
            pool = fresh_mood or fresh_any or mood_any or candidates
            arch_key, arch_name, _, arch_body = pool[s % len(pool)]
            used_in_show.add(arch_key)

            variant = s // len(self.UNIQUE_3D_BEAT_TEMPLATES)
            pal = self.UNIQUE_PALETTES[(s + variant * 3) % len(self.UNIQUE_PALETTES)]
            seed = round(1.17 + s * 1.37 + variant * 7.13, 2)
            fx_id = f"aifx3d_py_{arch_key}_{s+1}"
            fx_title = f"{arch_name}" + (f" V{variant+1}" if variant > 0 else "") + f" [{s+1}]"
            shader_code = (
                f"// 🎵 Unique Beat-Synced 3D FX: {fx_title} ({t_start}s-{t_end}s @ {detected_bpm} BPM)\n"
                f"function render3D(x, y, z, t, audio, params) {{\n"
                f"  const beatHz = {beat_hz} * (params.p1 || 1.0);\n"
                f"  const phase = (t * beatHz) % 1;\n"
                f"  const kick = Math.max(audio.bass || 0, Math.pow(Math.max(0, 1 - phase * 2.3), 2.1));\n"
                f"  const c1 = params.c1 || params.rgb1 || [6, 182, 212];\n"
                f"  const c2 = params.c2 || params.rgb2 || [245, 158, 11];\n"
                f"  const seed = {seed};\n"
                f"  {arch_body}\n"
                f"}}"
            )
            custom_fx_3d.append({"id": fx_id, "name": fx_title, "archetype": arch_key, "code": shader_code, "colors": list(pal)})
            cues.append({
                "name": f"{s+1}. {fx_title} ({t_start}s-{t_end}s)",
                "dur": cue_dur,
                "secStart": t_start,
                "secEnd": t_end,
                "kind": kind,
                "energy": round(e, 2),
                "shader3d": fx_id,
                "archetype": arch_key,
                "palette": list(pal),
                "crossfade_beats": 2,
                "crossfade_ms": int(max(650, min(1800, round((120.0 / max(60, detected_bpm)) * 1000)))),
            })

        self.state["design"]["customJsShader"] = custom_fx_3d[0]["code"] if custom_fx_3d else ""
        self.state["custom_ai_fx_3d"] = custom_fx_3d
        self.state["playlist"] = cues
        self.state["song_analysis"] = {
            "bpm": detected_bpm,
            "total_duration": total_duration,
            "effect_duration_sec": effect_duration_sec,
            "no_duplicates": bool(no_duplicates),
            "cue_count": len(cues),
            "unique_archetypes": len(set(c["archetype"] for c in cues)),
            "cues": cues,
            "custom_effects": custom_fx_3d,
        }
        return self.state["song_analysis"]
    # --- STEP 4: LIVE SELF-UPDATING SOFTWARE ENGINE ---
    def tool_self_update_software(self, command_text: str, html_file_path: str = "") -> List[Dict[str, Any]]:
        """Parses UI mutation requests (buttons, sliders, themes, branding) & optionally patches HTML on disk."""
        low = (command_text or "").lower()
        mutations: List[Dict[str, Any]] = []

        if any(w in low for w in ["theme", "emerald", "gold theme", "neon theme"]):
            th = "emerald" if "emerald" in low else ("gold" if "gold" in low else "neon")
            mutations.append({"kind": "theme", "themeKey": th, "label": f"Theme {th.upper()}"})

        if "slider" in low:
            if "glow" in low or "bright" in low:
                mutations.append({"kind": "slider", "label": "✨ Glow Boost", "prop": "glowBoost", "min": 0.4, "max": 2.2, "step": 0.1, "val": 1.3, "defaultVal": 1.0, "unit": "x"})
            else:
                mutations.append({"kind": "slider", "label": "🎚️ Master Speed", "prop": "speedMult", "min": 0.2, "max": 3.0, "step": 0.1, "val": 1.4, "defaultVal": 1.0, "unit": "x"})

        if any(w in low for w in ["button", "btn", "strobe", "macro", "blackout", "nikah"]):
            q = re.search(r"['\"]([^'\"]{2,30})['\"]", command_text)
            if "strobe" in low or "flash" in low:
                mutations.append({"kind": "button", "label": q.group(1) if q else "⚡ Strobe Blast", "action": "strobe_toggle", "colorClass": "btn-rose"})
            elif "nikah" in low or "gold" in low:
                mutations.append({"kind": "button", "label": q.group(1) if q else "👑 Nikah Gold Show", "action": "nikah_gold", "colorClass": "btn-amber"})
            elif "blackout" in low:
                mutations.append({"kind": "button", "label": q.group(1) if q else "⬛ Quick Blackout", "action": "blackout_toggle", "colorClass": "btn-rose"})
            else:
                mutations.append({"kind": "button", "label": q.group(1) if q else "🎲 AI Magic 3D", "action": "random_3d", "colorClass": "btn-purple"})

        self.state["ui_mutations"].extend(mutations)

        # Optional direct HTML self-patching on disk!
        if html_file_path and os.path.isfile(html_file_path) and mutations:
            with open(html_file_path, "r", encoding="utf-8") as hf:
                html_src = hf.read()
            marker = "let lastDiscoveredModel = '';"
            boot_line = f"let lastDiscoveredModel = '';\n  window.__PRELOADED_UI_MUTATIONS__ = {json.dumps(self.state['ui_mutations'])};"
            if marker in html_src:
                html_src = html_src.replace(marker, boot_line, 1)
                with open(html_file_path, "w", encoding="utf-8") as hf:
                    hf.write(html_src)

        return mutations

    # --- STEP 5: AUTONOMOUS SYSTEM-AWARE DECISION BRAIN ---
    def tool_autonomous_system_brain(self, auto_execute: bool = False) -> Dict[str, Any]:
        """Introspects hardware, ports, color order, wiring, layers & show cues to decide optimal next actions."""
        audit = self.tool_hardware_safety_audit()
        fx = self.state["fixture"]
        ctrl = self.state["ctrl"]
        layers = self.state["layers"]
        decisions: List[Dict[str, Any]] = []
        applied: List[str] = []
        score = 99

        prof_ports = CTRL_PROFILES.get(ctrl["profile"], {}).get("ports", 8)
        if audit["ports_used"] > prof_ports:
            score -= 22
            dec = {
                "id": "upgrade_controller",
                "severity": "CRITICAL",
                "decision": f"Switch controller from {ctrl['profile'].upper()} ({prof_ports}P) to T-8000A (8P)",
                "reason": f"{audit['active_leds']} LEDs require {audit['ports_used']} ports.",
            }
            decisions.append(dec)
            if auto_execute:
                ctrl.update({"profile": "t8000a", "ic": "WS2811", "order": "BRG", "maxPort": 1024, "volts": 12})
                applied.append(dec["decision"])

        if ctrl["ic"] == "WS2811" and int(ctrl["volts"]) == 12 and ctrl["order"] == "RGB":
            score -= 8
            dec = {
                "id": "fix_ws2811_order",
                "severity": "WARNING",
                "decision": "Set Color Order to BRG for 12V WS2811 pixel belts",
                "reason": "Prevents swapped Red/Blue channels on commercial 12V WS2811 strings.",
            }
            decisions.append(dec)
            if auto_execute:
                ctrl["order"] = "BRG"
                applied.append(dec["decision"])

        if fx["type"] == "cube3d" and ctrl["wiring"] != "3d-snake":
            score -= 7
            dec = {
                "id": "fix_cube_wiring",
                "severity": "WARNING",
                "decision": "Switch physical wiring to '3d-snake' for 3D Volumetric Cube",
                "reason": "Ensures layer-by-layer serpentine routing across Z slices.",
            }
            decisions.append(dec)
            if auto_execute:
                ctrl["wiring"] = "3d-snake"
                applied.append(dec["decision"])

        vis_layers = [l for l in layers if l.get("visible") and l.get("opacity", 0) > 0]
        if not vis_layers:
            score -= 25
            dec = {
                "id": "unmute_base_layer",
                "severity": "CRITICAL",
                "decision": "Enable Base 3D Volumetric Layer at 100% opacity",
                "reason": "All compositor layers were hidden, producing black output.",
            }
            decisions.append(dec)
            if auto_execute and layers:
                layers[0]["visible"] = True
                layers[0]["opacity"] = 100
                applied.append(dec["decision"])

        if len(self.state.get("playlist", [])) < 2:
            score -= 4
            dec = {
                "id": "build_multi_act_show",
                "severity": "RECOMMENDED",
                "decision": "Generate 4-Act Beat-Synced Show Playlist",
                "reason": "Multi-section cue transitions keep wedding/stage shows dynamic.",
            }
            decisions.append(dec)
            if auto_execute:
                self.tool_choreograph_audio(total_duration=24)
                applied.append(dec["decision"])

        if applied:
            self.tool_hardware_safety_audit()
            score = min(99, score + 15)

        res = {"health_score": max(50, score), "decisions": decisions, "auto_applied": applied}
        self.state["decisions"] = decisions
        return res

    # --- EXISTING ORDER PARSER, DESIGNER, AUDIT & EXPORTER ---
    def tool_parse_whatsapp_order(self, raw_message: str) -> Dict[str, Any]:
        msg = raw_message.lower()
        fx = self.state["fixture"]
        ctrl = self.state["ctrl"]

        m3 = re.search(r"(\d+)\s*[xX*×]\s*(\d+)\s*[xX*×]\s*(\d+)", raw_message)
        m2 = re.search(r"(\d+)\s*[xX*×]\s*(\d+)", raw_message)
        if m3:
            fx["type"] = "cube3d"
            fx["dimX"], fx["dimY"], fx["dimZ"] = int(m3.group(1)), int(m3.group(2)), int(m3.group(3))
            ctrl["wiring"] = "3d-snake"
        elif m2:
            fx["dimX"], fx["dimY"], fx["dimZ"] = int(m2.group(1)), int(m2.group(2)), 1

        if any(k in msg for k in ["billboard", "3d board", "anamorphic", "bahir aa", "pop out", "pop-out"]):
            fx["type"] = "billboard3d"
            if not m2:
                fx["dimX"], fx["dimY"] = 48, 28
        elif any(k in msg for k in ["kothi", "house", "building", "ghar", "front"]):
            fx["type"] = "kothi"
            fx["cutWindows"] = ("window" in msg or "khirki" in msg or "door" in msg or "gate" in msg)
        elif any(k in msg for k in ["couple", "dulha", "dulhan", "face", "portrait", "tasveer", "photo", "stand"]):
            fx["type"] = "portraitframe"
            if not m2:
                fx["dimX"], fx["dimY"] = 48, 64
        elif any(k in msg for k in ["tree", "megatree", "cone"]):
            fx["type"] = "megatree"
        elif any(k in msg for k in ["dj", "cylinder", "pillar", "round"]):
            fx["type"] = "cylinder"
        elif any(k in msg for k in ["dome", "sphere", "ball"]):
            fx["type"] = "sphere"
        elif any(k in msg for k in ["chandelier", "jhoomar", "ceiling"]):
            fx["type"] = "chandelier"
        elif any(k in msg for k in ["stage", "curved"]):
            fx["type"] = "curvedstage"
        elif any(k in msg for k in ["cube", "3d", "hanging"]):
            fx["type"] = "cube3d"

        norm_msg = re.sub(r"[-_\s]+", "", msg)
        ctrl_aliases = [
            ("t8000a", r"\bt[-_\s]?8000[a-z]?\b"),
            ("k8000c", r"\bk[-_\s]?8000[a-z]?\b"),
            ("t1000s", r"\b[tk][-_\s]?1000[a-z]?\b"),
            ("h802",   r"\bh[-_\s]?80[123]\b"),
            ("esp32",  r"\b(esp32|wled)\b"),
            ("arduino", r"\b(arduino|fastled)\b"),
            ("sp107e", r"\bsp[-_\s]?(105|107|611)e\b"),
        ]
        matched_ctrl = ""
        for k, pat in ctrl_aliases:
            if re.search(pat, raw_message, re.I):
                matched_ctrl = k
                break
        if not matched_ctrl:
            for key in CTRL_PROFILES:
                if key in norm_msg:
                    matched_ctrl = key
                    break
        if matched_ctrl and matched_ctrl in CTRL_PROFILES:
            ctrl["profile"] = matched_ctrl
            prof = CTRL_PROFILES[matched_ctrl]
            ctrl.update({"ic": prof["ic"], "order": prof["order"], "maxPort": prof["maxPort"], "volts": prof["volts"]})

        if "5v" in msg:
            ctrl["volts"] = 5
        elif "12v" in msg:
            ctrl["volts"] = 12
        for order in ["RGB", "GRB", "BRG", "RBG", "GBR", "BGR"]:
            if order.lower() in msg:
                ctrl["order"] = order

        if any(k in msg for k in ["bottom-left", "bottom left", "neeche baayein", "neeche left"]):
            ctrl["startCorner"] = "bl"
        elif any(k in msg for k in ["bottom-right", "bottom right", "neeche daayein"]):
            ctrl["startCorner"] = "br"
        elif any(k in msg for k in ["top-right", "top right", "oopar daayein"]):
            ctrl["startCorner"] = "tr"

        q = re.search(r"['\"]([^'\"]{2,40})['\"]", raw_message)
        if q:
            self.state["design"]["bannerText"] = q.group(1)

        return {"status": "parsed", "fixture": fx, "ctrl": ctrl, "bannerText": self.state["design"]["bannerText"]}

    def tool_generate_3d_design(self, prompt: str, custom_js_shader: str = "") -> Dict[str, Any]:
        p = prompt.lower()
        d = self.state["design"]
        if any(k in p for k in ["horse", "ghora", "running horse", "stallion"]):
            d.update({"theme": "3D Pop-Out Running Horse", "shader3d": "horse3d", "palette": "fire", "col1": "#f59e0b", "col2": "#06b6d4"})
        elif any(k in p for k in ["eagle", "shaheen", "baaz"]):
            d.update({"theme": "3D Golden Eagle", "shader3d": "eagle3d", "palette": "fire", "col1": "#f59e0b", "col2": "#22d3ee"})
        elif any(k in p for k in ["crown", "taj", "royal"]):
            d.update({"theme": "3D Royal Crown", "shader3d": "crown3d", "palette": "fire", "col1": "#f59e0b", "col2": "#ec4899"})
        elif any(k in p for k in ["tornado", "storm", "lightning"]):
            d.update({"theme": "3D Lightning Tornado", "shader3d": "tornado3d", "palette": "cyber", "col1": "#06b6d4", "col2": "#a855f7"})
        elif any(k in p for k in ["crystal", "diamond"]):
            d.update({"theme": "3D Diamond Lattice", "shader3d": "crystal3d", "palette": "cyber", "col1": "#22d3ee", "col2": "#f43f5e"})
        elif any(k in p for k in ["dna", "helix"]):
            d.update({"theme": "3D DNA Holo", "shader3d": "dna3d", "palette": "cyber", "col1": "#06b6d4", "col2": "#a855f7"})
        elif any(k in p for k in ["ring", "wedding", "shadi", "nikah", "gold"]):
            d.update({"theme": "Royal Golden Rings", "shader3d": "rings3d", "palette": "fire", "col1": "#f59e0b", "col2": "#f43f5e"})
        elif any(k in p for k in ["vortex", "dj", "club", "bhangra"]):
            d.update({"theme": "3D DJ Hyper-Vortex", "shader3d": "vortex3d", "palette": "cyber", "col1": "#22d3ee", "col2": "#ec4899"})
        else:
            d.update({"theme": "3D Shockwave Fireworks", "shader3d": "shockwave3d", "palette": "fire", "col1": "#f59e0b", "col2": "#06b6d4"})

        if custom_js_shader.strip():
            d["customJsShader"] = custom_js_shader.strip()
        elif not d["customJsShader"]:
            c1, c2 = hex_to_rgb(d["col1"]), hex_to_rgb(d["col2"])
            d["customJsShader"] = (
                f"// Auto-Generated by OpenPixel Python AI Agent v9.9\n"
                f"function render3D(x, y, z, t, audio, params) {{\n"
                f"  const r = Math.hypot(x, y, z);\n"
                f"  const w = Math.sin(r * 8.0 * params.p2 - t * 4.5 * params.p1) * 0.5 + 0.5;\n"
                f"  const beat = 0.8 + (audio.bass || 0) * 0.55;\n"
                f"  return [({c1[0]}*w+{c2[0]}*(1-w))*beat, ({c1[1]}*w+{c2[1]}*(1-w))*beat, ({c1[2]}*w+{c2[2]}*(1-w))*beat];\n"
                f"}}"
            )
        return {"status": "designed", "design": d}

    def tool_hardware_safety_audit(self) -> Dict[str, Any]:
        fx, ctrl = self.state["fixture"], self.state["ctrl"]
        prof_ports = CTRL_PROFILES.get(ctrl["profile"], {}).get("ports", 8)
        leds, _, _ = build_3d_fixture(fx["type"], fx["dimX"], fx["dimY"], fx["dimZ"], fx.get("cutWindows", False))
        wired = apply_physical_wiring(leds, fx["type"], fx["dimX"], fx["dimY"], fx["dimZ"],
                                      ctrl["wiring"], ctrl["startCorner"], ctrl["maxPort"],
                                      bool(ctrl.get("balancePorts", True)), prof_ports)
        active_leds = len(wired)
        max_p = max(16, int(ctrl["maxPort"]))
        ports_used = max([l.port for l in wired], default=1)
        volts = int(ctrl["volts"])
        peak_watts = round(active_leds * (0.36 if volts == 12 else 0.30))
        rec_amps = math.ceil((peak_watts / volts) * 1.2)
        inject_interval = 100 if volts == 12 else 50

        audit = {
            "active_leds": active_leds,
            "ports_used": ports_used,
            "max_per_port": max_p,
            "voltage": f"{volts}V DC",
            "peak_watts": peak_watts,
            "recommended_smps_amps": rec_amps,
            "power_injection_every_n_leds": inject_interval,
            "total_injection_points": max(1, math.ceil(active_leds / inject_interval)),
        }
        self.state["audit"] = audit
        self.tool_generate_client_quote()
        return audit

    def tool_generate_client_quote(self, rate_per_px: int = 18) -> Dict[str, Any]:
        audit = self.state.get("audit") or self.tool_hardware_safety_audit()
        fx, ctrl = self.state["fixture"], self.state["ctrl"]
        n_leds, volts = audit["active_leds"], int(ctrl["volts"])
        strings_50px = math.ceil(n_leds / 50)
        smps_60a = math.ceil(audit["recommended_smps_amps"] / 55.0)
        wire_meters = math.ceil(audit["total_injection_points"] * 4.5 + 10)
        est_pkr = (n_leds * rate_per_px) + (smps_60a * 3200) + 6500 + (wire_meters * 140)
        self.state["quote"] = {
            "active_leds": n_leds,
            "pixel_strings_50px": strings_50px,
            "smps_count_60a": smps_60a,
            "power_wire_meters": wire_meters,
            "estimated_pkr": est_pkr,
            "whatsapp_text_ur": (
                f"Assalam-o-Alaikum! *{fx['type'].upper()} ({fx['dimX']}×{fx['dimY']})* BOM & Quotation:\n"
                f"• Active LEDs : {n_leds} px ({strings_50px} strings / 50px)\n"
                f"• Controller  : {ctrl['profile'].upper()} ({ctrl['ic']} • {ctrl['order']}) — {audit['ports_used']} Ports\n"
                f"• Power SMPS  : {smps_60a}× {volts}V 60A ({audit['peak_watts']}W / {audit['recommended_smps_amps']}A)\n"
                f"• Copper Wire : ~{wire_meters}m 2.5mm ({audit['total_injection_points']} injection pts)\n"
                f"• Est. Total  : ~PKR {est_pkr:,}"
            ),
        }
        return self.state["quote"]

    @staticmethod
    def detect_chat_language(text: str) -> str:
        if not text or not text.strip():
            return "en"
        if re.search(r"[\u0600-\u06FF]", text):
            return "ur"
        words = set(re.findall(r"[a-zA-Z]+", text.lower()))
        markers = {
            "banao", "bana", "karo", "lagao", "chahiye", "khirki", "neeche", "upar",
            "baayein", "daayein", "rang", "gaana", "tasveer", "mein", "ma", "hai",
            "aur", "se", "par", "ko", "ka", "ki", "ke", "tyar", "tayyar", "khud", "wagara"
        }
        return "ur" if len(words.intersection(markers)) >= 2 else "en"

    def tool_generate_electrician_guide(self, lang: str = "auto", user_prompt: str = "") -> str:
        fx, ctrl = self.state["fixture"], self.state["ctrl"]
        audit = self.state.get("audit") or self.tool_hardware_safety_audit()
        resolved = self.detect_chat_language(user_prompt) if lang == "auto" else lang
        ctrl_name = CTRL_PROFILES.get(ctrl["profile"], {}).get("name", ctrl["profile"].upper())
        size_str = f"{fx['dimX']}x{fx['dimY']}" + (f"x{fx['dimZ']}" if fx["type"] == "cube3d" else "")

        en_note = (
            f"=== OPENPIXEL v9.9 HARDWARE & WIRING GUIDE (ENGLISH) ===\n"
            f"• Fixture / Size       : {fx['type'].upper()} ({size_str}) — {audit['active_leds']} Active LEDs\n"
            f"• Controller & Ports   : {ctrl_name} ({ctrl['ic']}) • {audit['ports_used']} Port(s)\n"
            f"• Wiring & Start       : {ctrl['wiring']} starting from {ctrl['startCorner'].upper()}\n"
            f"• Power Supply (SMPS)  : {audit['voltage']} — Min {audit['recommended_smps_amps']}A ({audit['peak_watts']}W peak)\n"
            f"• Power Injection      : Every {audit['power_injection_every_n_leds']} LEDs\n"
            f"• SD Files             : Copy show_{ctrl['order']}.bin first (RGB/BRG/GRB all included)."
        )
        ur_note = (
            f"=== OPENPIXEL v9.9 HARDWARE & WIRING GUIDE (URDU) ===\n"
            f"• Fixture / Size       : {fx['type'].upper()} ({size_str}) — {audit['active_leds']} Active Pixels\n"
            f"• Controller & Ports   : {ctrl_name} ({ctrl['ic']}) • {audit['ports_used']} Port(s)\n"
            f"• Data Wire & Pattern  : {ctrl['startCorner'].upper()} kone se {ctrl['wiring']} wiring\n"
            f"• Power Supply (SMPS)  : {audit['voltage']} — Kam az kam {audit['recommended_smps_amps']} Amp ({audit['peak_watts']}W)\n"
            f"• Power Injection      : Har {audit['power_injection_every_n_leds']} LEDs ke baad direct power dein\n"
            f"• SD Card File         : Pehle show_{ctrl['order']}.bin lagayein (RGB/BRG/GRB teeno mojood hain)."
        )
        if resolved == "en":
            return en_note
        if resolved == "ur":
            return ur_note
        return f"{en_note}\n\n{ur_note}"

    def tool_export_client_pack(self, output_dir: str = "client_order_output",
                                duration_sec: int = 6, fps: int = 20,
                                lang: str = "auto", user_prompt: str = "") -> Dict[str, Any]:
        os.makedirs(output_dir, exist_ok=True)
        fx, ctrl, des = self.state["fixture"], self.state["ctrl"], self.state["design"]
        audit = self.tool_hardware_safety_audit()

        prof_ports = CTRL_PROFILES.get(ctrl["profile"], {}).get("ports", 8)
        leds, uv_w, uv_h = build_3d_fixture(fx["type"], fx["dimX"], fx["dimY"], fx["dimZ"], fx.get("cutWindows", False))
        wired = apply_physical_wiring(leds, fx["type"], fx["dimX"], fx["dimY"], fx["dimZ"],
                                      ctrl["wiring"], ctrl["startCorner"], ctrl["maxPort"],
                                      bool(ctrl.get("balancePorts", True)), prof_ports)
        n_leds = len(wired)
        frames = max(10, int(duration_sec) * int(fps))
        gamma = float(ctrl["gamma"])
        gamma_lut = [int(round(((i / 255.0) ** gamma) * 255.0)) for i in range(256)]
        bpm = self.state.get("song_analysis", {}).get("bpm", 126)

        rendered_frames: List[List[Tuple[int, int, int]]] = []
        for f in range(frames):
            t = f / float(fps)
            beat_phase = (t * (bpm / 60.0)) % 1.0
            beat_kick = max(0.0, 1.0 - beat_phase * 2.3) ** 2
            rgb_list = render_frame_rgb(
                wired, des["shader3d"], t, des["speed"], des["zoom"],
                des["palette"], des["col1"], des["col2"], bass=beat_kick * 0.75
            )
            rendered_frames.append([(gamma_lut[r], gamma_lut[g], gamma_lut[b]) for (r, g, b) in rgb_list])

        exported_bins: List[str] = []
        for order in ("RGB", "BRG", "GRB"):
            bin_path = os.path.join(output_dir, f"show_{ctrl['profile']}_{n_leds}px_{order}.bin")
            header = bytearray(20)
            header[0:4] = b"OPX3"
            header[4] = 2
            struct.pack_into("<H", header, 5, n_leds)
            header[7] = audit["ports_used"]
            struct.pack_into("<H", header, 8, int(ctrl["maxPort"]))
            header[10] = int(fps)
            header[11] = 100
            header[12] = ORDER_MAP.get(order, 0)
            struct.pack_into("<I", header, 13, frames)

            payload = bytearray(frames * n_leds * 3)
            pos = 0
            for frame_rgb in rendered_frames:
                for (r, g, b) in frame_rgb:
                    c0, c1, c2 = order_channels(r, g, b, order)
                    payload[pos], payload[pos + 1], payload[pos + 2] = c0, c1, c2
                    pos += 3

            with open(bin_path, "wb") as bf:
                bf.write(header)
                bf.write(payload)
            exported_bins.append(bin_path)

        opx_project = {
            "format": "OpenPixel3D",
            "version": "9.9",
            "fixture": {"type": fx["type"], "dimX": fx["dimX"], "dimY": fx["dimY"], "dimZ": fx["dimZ"], "mask": [l.active for l in leds]},
            "ctrl": ctrl,
            "ui_mutations": self.state.get("ui_mutations", []),
            "current": {
                "layers": self.state["layers"],
                "fx3d": {"type": des["shader3d"], "speed": des["speed"], "zoom": des["zoom"], "palette": des["palette"], "col1": des["col1"], "col2": des["col2"]},
                "text": {"content": des["bannerText"], "size": 65, "speed": 45, "dir": "ltr", "style": "gold", "color": "#fde047", "offset": 0},
                "code": {"preset": "ai_v99", "src": des["customJsShader"], "p1": 1.0, "p2": 1.0, "col1": des["col1"], "col2": des["col2"]},
            },
            "playlist": self.state.get("playlist", []),
        }
        opx_path = os.path.join(output_dir, f"OpenPixel3D_{fx['type']}_{n_leds}px.opx.json")
        with open(opx_path, "w", encoding="utf-8") as jf:
            json.dump(opx_project, jf, indent=2)

        csv_path = os.path.join(output_dir, f"wiring_map_{n_leds}px.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as cf:
            writer = csv.writer(cf)
            writer.writerow(["WireOrder", "Port", "PortPixelIdx", "GridX", "GridY", "GridZ", "PosX", "PosY", "PosZ", "UV_X", "UV_Y"])
            for l in wired:
                writer.writerow([l.wire_order, l.port, l.port_idx, l.gx, l.gy, l.gz, round(l.x, 3), round(l.y, 3), round(l.z, 3), l.uvx, l.uvy])

        ledmap_path = os.path.join(output_dir, "ledmap.json")
        with open(ledmap_path, "w", encoding="utf-8") as lf:
            json.dump({"n": "OpenPixel_v99_v18_Map", "width": uv_w, "height": uv_h, "map": [l.idx for l in wired]}, lf)

        guide_path = os.path.join(output_dir, "electrician_guide_EN_UR.txt")
        with open(guide_path, "w", encoding="utf-8") as uf:
            uf.write(self.tool_generate_electrician_guide(lang="both", user_prompt=user_prompt))

        wiring_img_path = os.path.join(output_dir, f"wiring_diagram_{ctrl['profile']}_{fx['type']}.png")
        wiring_res = self.tool_generate_wiring_diagram(output_path=wiring_img_path, prompt=user_prompt, lang=lang)

        return {
            "status": "exported",
            "output_dir": os.path.abspath(output_dir),
            "opx_project": opx_path,
            "bin_files": exported_bins,
            "wiring_csv": csv_path,
            "ledmap_json": ledmap_path,
            "guide_file": guide_path,
            "wiring_diagram_png": wiring_res.get("image_path", ""),
            "audit": audit,
            "quote": self.state.get("quote", {}),
        }

    def tool_generate_wiring_diagram(self, output_path: str = "wiring_diagram.png",
                                     prompt: str = "", lang: str = "auto") -> Dict[str, Any]:
        """Generates a 1920x1080 Dark-Mode Technical Wiring Diagram PNG + step-by-step explanation."""
        if prompt:
            self.tool_parse_whatsapp_order(prompt)
        audit = self.tool_hardware_safety_audit()
        fx, ctrl = self.state["fixture"], self.state["ctrl"]
        ctrl_info = CTRL_PROFILES.get(ctrl["profile"], CTRL_PROFILES["t8000a"])
        hw_ports = int(ctrl_info.get("ports", 8))
        is_cube = fx["type"] == "cube3d"
        active_ports = fx["dimZ"] if (is_cube and hw_ports >= 4 and fx["dimZ"] <= hw_ports) else max(1, min(8, audit["ports_used"]))
        per_port_px = (fx["dimX"] * fx["dimY"]) if (is_cube and active_ports == fx["dimZ"]) else math.ceil(audit["active_leds"] / max(1, active_ports))
        dim_str = f"{fx['dimX']}x{fx['dimY']}x{fx['dimZ']}" if is_cube else f"{fx['dimX']}x{fx['dimY']}"
        volts = int(ctrl["volts"])
        explanation = self.tool_generate_electrician_guide(lang=lang, user_prompt=prompt)

        img_b64 = ""
        saved_path = ""
        if HAS_PIL:
            W, H = 1920, 1080
            img = Image.new("RGB", (W, H), (7, 12, 23))
            draw = ImageDraw.Draw(img)
            try:
                f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
                f_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
                f_med = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
                f_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 14)
            except Exception:
                f_title = f_sub = f_med = f_sm = ImageFont.load_default()

            # CAD grid & border
            for gx in range(28, W - 28, 40):
                draw.line([(gx, 28), (gx, H - 28)], fill=(14, 25, 44), width=1)
            for gy in range(28, H - 28, 40):
                draw.line([(28, gy), (W - 28, gy)], fill=(14, 25, 44), width=1)
            draw.rectangle([28, 28, W - 28, H - 28], outline=(100, 116, 139), width=2)
            draw.line([(28, 136), (1500, 136), (1540, 96), (1540, 28)], fill=(34, 211, 238), width=2)

            # Header
            draw.text((52, 48), f"TECHNICAL WIRING DIAGRAM: {ctrl_info['name'].upper()} ({hw_ports}-PORT) TO {dim_str} {fx['type'].upper()}", fill=(248, 250, 252), font=f_title)
            draw.text((52, 98), f"DARK MODE ENGINEERING SPECIFICATION | {active_ports}-CHANNEL CONTROL | {ctrl['ic']} ({ctrl['order']}) | {volts}V DC", fill=(148, 163, 184), font=f_sub)

            # Controller Box
            cX, cY, cW, cH = 115, 195, 335, 495
            draw.rounded_rectangle([cX, cY, cX + cW, cY + cH], radius=14, fill=(15, 23, 42), outline=(100, 116, 139), width=2)
            draw.line([(cX, cY + 46), (cX + cW, cY + 46)], fill=(71, 85, 105), width=2)
            draw.text((cX + 36, cY + 14), f"{ctrl_info['name'].upper()} ({hw_ports}-PORT)", fill=(248, 250, 252), font=f_med)

            port_step = min(52, (cH - 85) // max(1, active_ports))
            port_anchors = []
            for p in range(active_ports):
                py = cY + 72 + p * port_step
                tx = cX + cW - 34
                draw.text((cX + 24, py + 4), f"PORT {p+1} ({per_port_px}px)", fill=(103, 232, 249), font=f_sm)
                draw.text((tx - 48, py - 4), "DAT", fill=(148, 163, 184), font=f_sm)
                draw.text((tx - 48, py + 14), "GND", fill=(148, 163, 184), font=f_sm)
                draw.ellipse([tx - 6, py - 2, tx + 6, py + 10], fill=(30, 41, 59), outline=(148, 163, 184), width=2)
                draw.ellipse([tx - 6, py + 16, tx + 6, py + 28], fill=(30, 41, 59), outline=(148, 163, 184), width=2)
                port_anchors.append((tx + 8, py + 4, py + 22))

            # PSU Box
            pX, pY, pW, pH = 115, 762, 315, 195
            draw.rounded_rectangle([pX, pY, pX + pW, pY + pH], radius=14, fill=(15, 23, 42), outline=(100, 116, 139), width=2)
            draw.line([(pX, pY + 44), (pX + pW, pY + 44)], fill=(71, 85, 105), width=2)
            draw.text((pX + 20, pY + 13), f"{volts}V SMPS ({audit['recommended_smps_amps']}A / {audit['peak_watts']}W)", fill=(248, 250, 252), font=f_med)
            ptx = pX + pW - 32
            draw.text((pX + 22, pY + 70), "AC INPUT (L/N/PE)", fill=(203, 213, 225), font=f_sm)
            draw.text((pX + 22, pY + 110), f"+V OUT (+{volts}V DC)", fill=(252, 165, 165), font=f_sm)
            draw.text((pX + 22, pY + 150), "GND OUT (0V / -)", fill=(148, 163, 184), font=f_sm)
            for ty in (pY + 76, pY + 116, pY + 156):
                draw.ellipse([ptx - 7, ty - 7, ptx + 7, ty + 7], fill=(30, 41, 59), outline=(148, 163, 184), width=2)

            # Isometric Fixture Schematic on Right
            fx_cx, fx_cy = 1435, 420
            targets = []
            if is_cube:
                nl = max(4, min(8, fx["dimZ"]))
                ng = max(5, min(8, min(fx["dimX"], fx["dimY"])))
                base_y = fx_cy - ((nl - 1) * 34) // 2 - 44
                for lz in range(nl):
                    pD = (fx_cx - (ng - 1) * 23, base_y + (ng - 1) * 12 + (nl - 1 - lz) * 34)
                    pB = (fx_cx + (ng - 1) * 23, base_y + (ng - 1) * 12 + (nl - 1 - lz) * 34)
                    pA = (fx_cx, base_y + (nl - 1 - lz) * 34)
                    pC = (fx_cx, base_y + 2 * (ng - 1) * 12 + (nl - 1 - lz) * 34)
                    draw.polygon([pA, pB, pC, pD], outline=(34, 211, 238))
                    draw.text((pB[0] + 28, pB[1] - 6), f"}} LAYER {lz+1}", fill=(226, 232, 240), font=f_sm)
                    targets.append((pD[0] - 14, pD[1]))
                    for gy in range(ng):
                        for gx in range(ng):
                            if lz == nl - 1 or gx == ng - 1 or gy == ng - 1:
                                lx = fx_cx + (gx - gy) * 23
                                ly = base_y + (gx + gy) * 12 + (nl - 1 - lz) * 34
                                col = (232, 121, 249) if (gx + gy + lz) % 2 == 0 else (56, 189, 248)
                                draw.ellipse([lx - 4, ly - 4, lx + 4, ly + 4], fill=col)
            else:
                sx, sy = 1230, 230
                draw.rectangle([sx - 12, sy - 12, sx + 410, sy + 350], fill=(15, 23, 42), outline=(100, 116, 139), width=2)
                for r in range(10):
                    for c in range(14):
                        lx, ly = sx + c * 29, sy + r * 34
                        col = (34, 211, 238) if (c + r) % 2 == 0 else (245, 158, 11)
                        draw.ellipse([lx - 4, ly - 4, lx + 4, ly + 4], fill=col)
                for p in range(active_ports):
                    frac = 0.5 if active_ports == 1 else p / (active_ports - 1)
                    targets.append((sx - 20, int(sy + 20 + frac * 310)))

            # Route cyan data lines
            ordered_t = list(reversed(targets)) if is_cube else targets
            for i in range(active_ports):
                sx, sy, _ = port_anchors[i]
                dx, dy = ordered_t[min(i, len(ordered_t) - 1)]
                bx = 640 + i * 30
                draw.line([(sx, sy), (bx, sy), (bx + 24, dy), (dx, dy)], fill=(34, 211, 238), width=4)
                draw.text((cX + cW + 65, sy - 18), f"DAT {i+1}", fill=(226, 232, 240), font=f_sm)

            # Common GND + Red/Black Power Rails
            last_gnd_x, _, last_gnd_y = port_anchors[-1]
            draw.line([(ptx + 8, pY + 156), (ptx + 44, pY + 156), (ptx + 44, last_gnd_y), (last_gnd_x, last_gnd_y)], fill=(163, 230, 53), width=4)
            draw.text((ptx + 110, 712), "COMMON GND (CRITICAL)", fill=(254, 240, 138), font=f_med)
            draw.line([(ptx + 8, pY + 116), (790, pY + 116), (820, 635), (1210, 635)], fill=(239, 68, 68), width=6)
            draw.line([(ptx + 8, pY + 156), (825, pY + 156), (855, 660), (1210, 660)], fill=(100, 116, 139), width=5)
            draw.text((540, pY + 94), f"+V (+{volts}V POWER RAIL)", fill=(252, 165, 165), font=f_med)
            draw.text((540, pY + 168), "GND (GROUND RAIL)", fill=(203, 213, 225), font=f_med)

            # Bottom Center Serpentine Inset + Bottom Right Title Block
            draw.rounded_rectangle([865, 695, 1400, 1025], radius=14, fill=(13, 21, 38), outline=(100, 116, 139), width=2)
            draw.text((970, 712), f"{ctrl['wiring'].upper()} SERPENTINE DETAIL", fill=(248, 250, 252), font=f_med)
            draw.text((975, 738), f"START CORNER: {ctrl['startCorner'].upper()} • INJ EVERY {audit['power_injection_every_n_leds']} LEDs", fill=(148, 163, 184), font=f_sm)

            pts_mini = []
            for rr in range(6):
                rev = (rr % 2 == 1)
                for cc in range(8):
                    xc = (7 - cc) if rev else cc
                    pts_mini.append((1025 + xc * 32, 975 - rr * 34))
            draw.line(pts_mini, fill=(34, 211, 238), width=2)
            for idx_m, (mx, my) in enumerate(pts_mini):
                col = (16, 185, 129) if idx_m == 0 else ((56, 189, 248) if idx_m % 2 == 0 else (232, 121, 249))
                draw.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=col)

            # Title block
            draw.rectangle([1495, 922, 1880, 1040], fill=(11, 18, 34), outline=(100, 116, 139), width=2)
            draw.text((1508, 934), f"DWG: OPX-{ctrl['profile'].upper()}-{fx['type'][:4].upper()}-01", fill=(226, 232, 240), font=f_sm)
            draw.text((1508, 972), f"PSU: {volts}V {audit['recommended_smps_amps']}A ({audit['peak_watts']}W)", fill=(103, 232, 249), font=f_sm)
            draw.text((1508, 1008), f"SYS: {dim_str} {fx['type'].upper()} ({audit['active_leds']}px)", fill=(253, 224, 71), font=f_sm)

            if output_path:
                os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
                img.save(output_path, format="PNG")
                saved_path = os.path.abspath(output_path)
            bio = io.BytesIO()
            img.save(bio, format="PNG")
            img_b64 = base64.b64encode(bio.getvalue()).decode("ascii")

        return {
            "status": "generated" if HAS_PIL else "pil_missing",
            "image_path": saved_path,
            "image_b64": img_b64,
            "explanation": explanation,
            "audit": audit,
        }


    def tool_ai_image_chat(
        self,
        prompt: str,
        output_path: str = "client_order_output/ai_chat_image.png",
        style: str = "wiring_cad",
        history: Optional[List[Dict[str, str]]] = None,
        ref_image_b64: str = "",
        api_key: str = "",
        lang: str = "auto",
    ) -> Dict[str, Any]:
        """Conversational AI Image Chat Engine (Gemini multi-turn image gen/edit + Pillow CAD fallback)."""
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        key = (api_key or os.environ.get("GEMINI_API_KEY", "")).strip()
        if key:
            import urllib.request
            contents = []
            for turn in (history or [])[-6:]:
                contents.append({
                    "role": "user" if turn.get("role") == "user" else "model",
                    "parts": [{"text": str(turn.get("text", ""))}]
                })
            parts = []
            if ref_image_b64:
                raw_b64 = ref_image_b64.split(",", 1)[1] if "," in ref_image_b64 else ref_image_b64
                parts.append({"inlineData": {"mimeType": "image/png", "data": raw_b64}})
            style_prefix = {
                "wiring_cad": "Create a crisp 16:9 dark-mode technical LED wiring diagram schematic (neon CAD blueprint style) for: ",
                "led_render": "Create a photorealistic 16:9 dark-night 3D LED lighting architectural render for: ",
                "freeform": "Generate a high-resolution image matching this request: ",
            }.get(style, "")
            parts.append({"text": f"{style_prefix}{prompt}. Also provide a concise wiring/design explanation in the user's language."})
            contents.append({"role": "user", "parts": parts})

            for model in ("gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"):
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                    req = urllib.request.Request(
                        url,
                        data=json.dumps({
                            "contents": contents,
                            "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]}
                        }).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=45) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    out_parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                    img_part = next((p for p in out_parts if isinstance(p, dict) and p.get("inlineData", {}).get("data")), None)
                    txt_reply = "\n".join(p.get("text", "") for p in out_parts if isinstance(p, dict) and p.get("text")).strip()
                    if img_part:
                        img_b64 = img_part["inlineData"]["data"]
                        with open(output_path, "wb") as f_out:
                            f_out.write(base64.b64decode(img_b64))
                        return {
                            "ok": True,
                            "engine": f"gemini:{model}",
                            "image_path": os.path.abspath(output_path),
                            "image_b64": f"data:image/png;base64,{img_b64}",
                            "explanation": txt_reply,
                        }
                except Exception:
                    continue

        res = self.tool_generate_wiring_diagram(output_path=output_path, prompt=prompt, lang=lang)
        res["engine"] = "offline_cad_fallback"
        return res


# ==============================================================================
# STEP 6: PERSISTENT AI MEMORY, MULTI-MODAL CHAT & WORKFLOW ORCHESTRATOR
# ==============================================================================

class AgentMemoryStore:
    """Persistent JSON memory so the AI Agent remembers past chats, songs, images & used FX."""

    def __init__(self, filepath: str = "openpixel_agent_memory.json"):
        self.filepath = filepath
        self.data: Dict[str, Any] = {
            "chat_history": [],
            "facts": [],
            "last_song": None,
            "last_image": None,
            "used_effect_keys": [],
            "generated_shows": [],
        }
        self.load()

    def load(self):
        if os.path.isfile(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    for k in self.data:
                        if k in loaded:
                            self.data[k] = loaded[k]
            except Exception:
                pass

    def save(self):
        self.data["chat_history"] = self.data["chat_history"][-80:]
        self.data["facts"] = self.data["facts"][-50:]
        self.data["used_effect_keys"] = self.data["used_effect_keys"][-250:]
        self.data["generated_shows"] = self.data["generated_shows"][-15:]
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def add_turn(self, role: str, text: str):
        self.data["chat_history"].append({"role": role, "text": str(text)[:1200], "ts": int(time.time())})
        self.save()

    def add_fact(self, fact: str):
        clean = str(fact or "").strip()
        if clean and clean not in self.data["facts"]:
            self.data["facts"].append(clean)
            self.save()

    def reset(self):
        self.data = {
            "chat_history": [],
            "facts": [],
            "last_song": None,
            "last_image": None,
            "used_effect_keys": [],
            "generated_shows": [],
        }
        self.save()


class OpenPixelAIAgent:
    def __init__(self, memory_path: str = "openpixel_agent_memory.json"):
        self.tools = OpenPixelAgentTools()
        self.memory = AgentMemoryStore(memory_path)
        self.gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
        self.openai_key = os.environ.get("OPENAI_API_KEY", "").strip()

    def chat_turn(
        self,
        message: str = "",
        image_path: str = "",
        image_b64: str = "",
        wav_path: str = "",
        effect_duration: Optional[int] = None,
        no_duplicates: bool = True,
        total_duration: int = 60,
    ) -> Dict[str, Any]:
        """Stateful conversational AI turn with persistent memory, image/song understanding & beat timeline."""
        msg = (message or "").strip()
        low = msg.lower()
        if msg:
            self.memory.add_turn("user", msg)

        if any(k in low for k in ["memory reset", "reset memory", "clear memory"]):
            self.memory.reset()
            reply = "AI Agent memory reset ho gayi hai. Ab fresh memory active hai."
            return {"ok": True, "reply": reply, "memory": self.memory.data}

        if any(k in low for k in ["pichli chat", "kya yaad", "show memory", "memory dikhao", "remember"]):
            recent = self.memory.data["chat_history"][-6:]
            facts = self.memory.data["facts"][-8:]
            reply = (
                f"AI Agent Memory Active ({len(self.memory.data['chat_history'])} turns, {len(facts)} facts).\n"
                f"Last Song: {self.memory.data.get('last_song')}\n"
                f"Last Image: {self.memory.data.get('last_image')}\n"
                f"Facts: {', '.join(facts) if facts else 'None'}"
            )
            self.memory.add_turn("assistant", reply)
            return {"ok": True, "reply": reply, "recent_turns": recent, "memory": self.memory.data}

        vision_info = None
        if image_path and os.path.isfile(image_path):
            vision_info = self.tools.tool_analyze_visual_media(image_path)
            self.memory.data["last_image"] = {
                "source": os.path.basename(image_path),
                "palette": vision_info.get("palette_hex", []),
                "pattern": vision_info.get("pattern", "visual"),
            }
            self.memory.add_fact(f"Analyzed image {os.path.basename(image_path)} ({vision_info.get('pattern')})")
        elif image_b64:
            self.memory.data["last_image"] = {"source": "uploaded_base64_image", "size_bytes": len(image_b64)}
            self.memory.add_fact("Received image in chat")

        if wav_path and os.path.isfile(wav_path):
            self.memory.data["last_song"] = {"path": wav_path, "name": os.path.basename(wav_path)}
            self.memory.add_fact(f"Uploaded song {os.path.basename(wav_path)}")

        # Parse requested duration (e.g. 10s) from natural Roman Urdu / English prompt
        dur_match = re.search(r"(?:duration|har\s*effect|each\s*effect|per\s*effect)?\s*(\d{1,2})\s*(?:s|sec|second|seconds)\b", low)
        parsed_dur = int(dur_match.group(1)) if dur_match else (int(effect_duration) if effect_duration else 10)
        wants_timeline = bool(wav_path) or (
            any(k in low for k in ["song", "beat", "timeline", "gana", "track"])
            and any(k in low for k in ["effect", "fx", "bana", "set", "duplicate", "dublicate", "duration"])
        )

        if wants_timeline:
            active_wav = wav_path or (self.memory.data.get("last_song") or {}).get("path", "")
            choreo = self.tools.tool_choreograph_audio(
                wav_path=active_wav,
                total_duration=total_duration,
                effect_duration_sec=parsed_dur,
                no_duplicates=no_duplicates,
                used_keys_history=self.memory.data.get("used_effect_keys", []),
            )
            for c in choreo["cues"]:
                self.memory.data["used_effect_keys"].append(c["archetype"])
            self.memory.data["generated_shows"].append({
                "song": os.path.basename(active_wav) if active_wav else "Demo Track",
                "bpm": choreo["bpm"],
                "cue_count": choreo["cue_count"],
                "effect_duration_sec": parsed_dur,
            })
            self.memory.add_fact(f"Generated {choreo['cue_count']} unique {parsed_dur}s beat-synced effects @ {choreo['bpm']} BPM")
            reply = (
                f"Done! {choreo['cue_count']} bilkul naye unique 3D effects (0 duplicates, har effect {parsed_dur}s) "
                f"@ {choreo['bpm']} BPM beat ke hisaab se timeline mein set kar diye gaye hain!"
            )
            self.memory.add_turn("assistant", reply)
            return {
                "ok": True,
                "reply": reply,
                "song_analysis": choreo,
                "playlist": choreo["cues"],
                "custom_effects": choreo["custom_effects"],
                "vision": vision_info,
                "memory_turns": len(self.memory.data["chat_history"]),
            }

        res = self.run_agent_workflow(user_prompt=msg, wav_path=wav_path, media_path=image_path, autopilot=True)
        reply = " | ".join(res.get("steps", [])) or "Command executed."
        self.memory.add_turn("assistant", reply)
        return {"ok": True, "reply": reply, "workflow": res, "vision": vision_info, "memory_turns": len(self.memory.data["chat_history"])}

    def run_agent_workflow(self, user_prompt: str = "", wav_path: str = "", media_path: str = "",
                           mutate_ui: str = "", html_path: str = "", autopilot: bool = True,
                           export_dir: str = "client_order_output", duration_sec: int = 6,
                           effect_duration_sec: int = 10, no_duplicates: bool = True,
                           lang: str = "auto") -> Dict[str, Any]:
        chat_lang = self.tools.detect_chat_language(user_prompt or mutate_ui) if lang == "auto" else lang
        steps_log: List[str] = []

        if user_prompt:
            self.memory.add_turn("user", user_prompt)
            parsed = self.tools.tool_parse_whatsapp_order(user_prompt)
            self.tools.tool_generate_3d_design(user_prompt)
            _dim_s = f"{parsed['fixture']['dimX']}x{parsed['fixture']['dimY']}" + (f"x{parsed['fixture']['dimZ']}" if parsed['fixture']['type'] == "cube3d" else "")
            steps_log.append(f"[Step 1] Parsed & Designed: {parsed['fixture']['type'].upper()} ({_dim_s}) on {parsed['ctrl']['profile'].upper()}")

        if media_path:
            vis = self.tools.tool_analyze_visual_media(media_path)
            self.memory.data["last_image"] = {"source": vis["source"], "palette": vis["palette_hex"], "pattern": vis["pattern"]}
            self.memory.save()
            steps_log.append(f"[Step 2] AI Vision Cloned '{vis['source']}': Palette={vis['palette_hex']} | Pattern={vis['pattern']} | ~{vis['estimated_bpm']} BPM")

        choreo = self.tools.tool_choreograph_audio(
            wav_path=wav_path,
            total_duration=max(effect_duration_sec * 3, duration_sec * 3),
            effect_duration_sec=effect_duration_sec,
            no_duplicates=no_duplicates,
            used_keys_history=self.memory.data.get("used_effect_keys", []),
        )
        for c in choreo["cues"]:
            self.memory.data["used_effect_keys"].append(c["archetype"])
        self.memory.save()
        steps_log.append(f"[Step 3] Beat-DSP Choreographed {choreo['cue_count']} unique {effect_duration_sec}s cues @ {choreo['bpm']} BPM ({choreo['total_duration']}s)")

        ui_cmd = mutate_ui or (user_prompt if any(k in user_prompt.lower() for k in ["button", "slider", "theme", "software ma"]) else "")
        if ui_cmd:
            muts = self.tools.tool_self_update_software(ui_cmd, html_file_path=html_path)
            steps_log.append(f"[Step 4] Self-Updating Engine applied {len(muts)} live UI modification(s)")

        brain = self.tools.tool_autonomous_system_brain(auto_execute=autopilot)
        steps_log.append(f"[Step 5] Autonomous System Brain Health={brain['health_score']}/99 | Auto-Fixed={len(brain['auto_applied'])} | Pending={len(brain['decisions'])}")

        export_res = self.tools.tool_export_client_pack(
            output_dir=export_dir, duration_sec=duration_sec, fps=20, lang=lang, user_prompt=user_prompt
        )
        steps_log.append(f"[Step 6] Exported .opx.json + 3 Fail-Safe .bin files to: {export_res['output_dir']}")

        guide_text = self.tools.tool_generate_electrician_guide(lang=lang, user_prompt=user_prompt)
        return {
            "detected_lang": chat_lang,
            "steps": steps_log,
            "state": self.tools.state,
            "brain": brain,
            "export": export_res,
            "delivery_guide": guide_text,
            "memory_turns": len(self.memory.data["chat_history"]),
        }


class StudioBridgeHandler(BaseHTTPRequestHandler):
    agent = OpenPixelAIAgent()

    def _send_json(self, payload: Dict[str, Any], code: int = 200):
        body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send_json({"ok": True})

    def do_GET(self):
        if self.path == "/health":
            self._send_json({
                "status": "online",
                "engine": "OpenPixel Python AI Agent v9.9 Ultra + Memory/Vision/Beat-Timeline",
                "numpy": HAS_NUMPY,
                "cv2": HAS_CV2,
                "memory_turns": len(self.agent.memory.data.get("chat_history", [])),
                "capabilities": ["ddp", "artnet", "vision", "beat_dsp", "unique_timeline", "memory_chat", "bom_quote", "brain", "self_update"],
            })
        elif self.path == "/api/memory":
            self._send_json({"ok": True, "memory": self.agent.memory.data})
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
        except (ValueError, UnicodeDecodeError) as exc:
            self._send_json({"ok": False, "error": f"Invalid JSON payload: {exc}"}, 400)
            return
        if self.path == "/api/sync_studio":
            for turn in (data.get("chat_history") or [])[-20:]:
                if isinstance(turn, dict) and turn.get("text"):
                    self.agent.memory.add_turn(turn.get("role", "user"), turn.get("text", ""))
            for fact in (data.get("facts") or [])[-20:]:
                self.agent.memory.add_fact(str(fact))
            for k in (data.get("used_effect_keys") or [])[-60:]:
                if k not in self.agent.memory.data["used_effect_keys"]:
                    self.agent.memory.data["used_effect_keys"].append(k)
            if data.get("last_song"):
                self.agent.memory.data["last_song"] = data["last_song"]
            if isinstance(data.get("playlist"), list) and data["playlist"]:
                self.agent.tools.state["playlist"] = data["playlist"]
            self.agent.memory.save()
            self._send_json({"ok": True, "synced_cues": len(self.agent.tools.state.get("playlist", [])), "memory": self.agent.memory.data})
            return
        if self.path == "/api/chat":
            result = self.agent.chat_turn(
                message=data.get("message", data.get("prompt", "")),
                image_path=data.get("image_path", ""),
                image_b64=data.get("image_b64", ""),
                wav_path=data.get("wav_path", ""),
                effect_duration=data.get("effect_duration", None),
                no_duplicates=bool(data.get("no_duplicates", True)),
                total_duration=int(data.get("total_duration", 60)),
            )
            self._send_json(result)
        elif self.path == "/api/agent":
            result = self.agent.run_agent_workflow(
                user_prompt=data.get("prompt", ""),
                wav_path=data.get("wav_path", ""),
                media_path=data.get("media_path", ""),
                mutate_ui=data.get("mutate_ui", ""),
                autopilot=bool(data.get("autopilot", True)),
                export_dir=data.get("export_dir", "client_order_output"),
                duration_sec=int(data.get("duration", 6)),
                effect_duration_sec=int(data.get("effect_duration", 10)),
                no_duplicates=bool(data.get("no_duplicates", True)),
                lang=data.get("lang", "auto"),
            )
            self._send_json(result)
        elif self.path == "/api/image_chat":
            res = self.agent.tools.tool_ai_image_chat(
                prompt=data.get("prompt", ""),
                output_path=data.get("output_path", "client_order_output/ai_chat_image.png"),
                style=data.get("style", "wiring_cad"),
                history=data.get("history", []),
                ref_image_b64=data.get("ref_image_b64", ""),
                api_key=data.get("api_key", ""),
                lang=data.get("lang", "auto"),
            )
            self._send_json(res)
        elif self.path == "/api/wiring_img":
            res = self.agent.tools.tool_generate_wiring_diagram(
                output_path=data.get("output_path", "client_order_output/wiring_diagram.png"),
                prompt=data.get("prompt", ""),
                lang=data.get("lang", "auto"),
            )
            self._send_json(res)
        elif self.path == "/api/stream_udp":
            raw = base64.b64decode(data.get("rgb_b64", "")) if data.get("rgb_b64") else b""
            if not raw:
                self._send_json({"ok": False, "error": "Empty RGB payload"}, 400)
                return
            proto = data.get("protocol", "ddp")
            target_ip = data.get("ip", "192.168.4.1")
            pkts = self.agent.tools.udp.send_artnet(target_ip, raw) if proto == "artnet" else self.agent.tools.udp.send_ddp(target_ip, raw)
            self._send_json({"ok": True, "protocol": proto, "packets": pkts, "bytes": len(raw)})
        else:
            self._send_json({"error": "Unknown endpoint"}, 404)

def main():
    parser = argparse.ArgumentParser(description="OpenPixel 3D AI Agent v9.9 Ultra")
    parser.add_argument("--prompt", type=str, default="", help="Client order or 3D design prompt")
    parser.add_argument("--media", type=str, default="", help="Reference image or video (.jpg/.png/.mp4) for AI Vision Cloning")
    parser.add_argument("--wav", type=str, default="", help="Song .wav file for DSP Beat & Drop Choreography")
    parser.add_argument("--mutate-ui", type=str, default="", help="Live software self-update command (add buttons/sliders/theme)")
    parser.add_argument("--html", type=str, default="", help="Optional Studio HTML path to permanently inject UI mutations")
    parser.add_argument("--autopilot", action="store_true", help="Enable Autonomous System Brain auto-fixing")
    parser.add_argument("--out", type=str, default="client_order_output", help="Output folder for .bin and .opx.json")
    parser.add_argument("--dur", type=int, default=6, help="Export duration in seconds")
    parser.add_argument("--server", action="store_true", help="Start local HTTP API server")
    parser.add_argument("--port", type=int, default=8765, help="Server port")
    parser.add_argument("--wiring-img", type=str, default="", help="Generate HD dark-mode technical wiring diagram PNG to this path")
    parser.add_argument("--lang", type=str, default="auto", choices=["auto", "both", "en", "ur"])
    args = parser.parse_args()

    agent = OpenPixelAIAgent()

    if args.server:
        server = HTTPServer(("127.0.0.1", args.port), StudioBridgeHandler)
        print(f"🤖 OpenPixel Python AI Agent v9.9 running on http://127.0.0.1:{args.port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")
        return

    if args.wiring_img:
        wres = agent.tools.tool_generate_wiring_diagram(output_path=args.wiring_img, prompt=args.prompt, lang=args.lang)
        print("✓ Generated HD Wiring Diagram PNG:", wres.get("image_path", ""))
        print("\n" + wres.get("explanation", ""))
        return

    if args.prompt or args.media or args.wav or args.mutate_ui:
        res = agent.run_agent_workflow(
            user_prompt=args.prompt, wav_path=args.wav, media_path=args.media,
            mutate_ui=args.mutate_ui, html_path=args.html, autopilot=args.autopilot,
            export_dir=args.out, duration_sec=args.dur, lang=args.lang,
        )
        print("\n".join(res["steps"]))
        print("\n" + res["delivery_guide"])
        q_txt = res.get("state", {}).get("quote", {}).get("whatsapp_text_ur", "")
        if q_txt:
            print("\n" + q_txt)
        return

    print("=================================================================")
    print("  🤖 OpenPixel 3D AI Agent v9.9 Ultra (Vision • Beat-DSP • Brain)")
    print("=================================================================")
    while True:
        try:
            user_in = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user_in or user_in.lower() in ("exit", "quit"):
            break
        res = agent.run_agent_workflow(user_prompt=user_in, autopilot=True, export_dir=args.out, duration_sec=args.dur, lang=args.lang)
        for s in res["steps"]:
            print(" ", s)
        print("\n" + res["delivery_guide"] + "\n")


if __name__ == "__main__":
    main()