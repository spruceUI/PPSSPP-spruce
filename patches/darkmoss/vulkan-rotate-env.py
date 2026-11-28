#!/usr/bin/env python3
"""Rotate all Vulkan output 180 degrees when PPSSPP_ROTATE=180.

The A10 Mini V4's panel is mounted upside down. Under OpenGL the rotated SDL
turns every frame with the RGA, but Vulkan presents through VK_KHR_display,
which reports no surface transform, so PPSSPP draws upright onto an upside-down
panel. PPSSPP already renders pre-rotated when an Android surface reports a 180
transform: g_display.rotation and rot_matrix turn the UI and the game alike,
while the swapchain itself stays as it is. Take that path on request.
"""
import sys

PATH = "Common/GPU/Vulkan/VulkanContext.cpp"
ANCHOR = "\t// Only log transforms if relevant.\n"
NEW = (
    "\t// spruce: PPSSPP_ROTATE=180 for a panel mounted upside down (see patches/darkmoss/vulkan-rotate-env.py).\n"
    "\tif (preTransform == VK_SURFACE_TRANSFORM_IDENTITY_BIT_KHR) {\n"
    "\t\tconst char *rotate = getenv(\"PPSSPP_ROTATE\");\n"
    "\t\tif (rotate && strcmp(rotate, \"180\") == 0) {\n"
    "\t\t\tg_display.rotation = DisplayRotation::ROTATE_180;\n"
    "\t\t\tg_display.rot_matrix.setRotationZ180();\n"
    "\t\t\tINFO_LOG(Log::G3D, \"PPSSPP_ROTATE=180: rotating all output\");\n"
    "\t\t}\n"
    "\t}\n\n"
)

with open(PATH) as f:
    src = f.read()

if src.count(ANCHOR) != 1:
    print(f"ERROR: expected one transform log anchor in {PATH}", file=sys.stderr)
    sys.exit(1)

with open(PATH, "w") as f:
    f.write(src.replace(ANCHOR, NEW + ANCHOR))
