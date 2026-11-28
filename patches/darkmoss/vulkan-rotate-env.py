#!/usr/bin/env python3
"""Rotate all Vulkan output when PPSSPP_ROTATE is 90, 180 or 270.

Under OpenGL the rotated SDL turns every frame with the RGA, but Vulkan
presents through VK_KHR_display, which reports no surface transform, so PPSSPP
draws unturned onto a panel that is mounted upside down (A10 Mini V4) or
sideways (V10, RG351P, XU Mini M). PPSSPP already renders pre-rotated when an
Android surface reports a transform: g_display.rotation and rot_matrix turn the
UI and the game alike. Take that path on request.

Android reports its extent in the rotated orientation, so PPSSPP swaps it back
to the panel's for 90/270. VK_KHR_display already reports the panel's own
(portrait) extent, so it is left as it is. The sizes are printed so a unit
where SDL does not report the screen as landscape is easy to spot.
"""
import sys

PATH = "Common/GPU/Vulkan/VulkanContext.cpp"
ANCHOR = "\t// Only log transforms if relevant.\n"
NEW = (
    "\t// spruce: PPSSPP_ROTATE=90/180/270 for a panel mounted sideways or upside down\n"
    "\t// (see patches/darkmoss/vulkan-rotate-env.py).\n"
    "\tif (preTransform == VK_SURFACE_TRANSFORM_IDENTITY_BIT_KHR) {\n"
    "\t\tconst char *rotate = getenv(\"PPSSPP_ROTATE\");\n"
    "\t\tif (rotate && strcmp(rotate, \"90\") == 0) {\n"
    "\t\t\tg_display.rotation = DisplayRotation::ROTATE_90;\n"
    "\t\t\tg_display.rot_matrix.setRotationZ90();\n"
    "\t\t} else if (rotate && strcmp(rotate, \"180\") == 0) {\n"
    "\t\t\tg_display.rotation = DisplayRotation::ROTATE_180;\n"
    "\t\t\tg_display.rot_matrix.setRotationZ180();\n"
    "\t\t} else if (rotate && strcmp(rotate, \"270\") == 0) {\n"
    "\t\t\tg_display.rotation = DisplayRotation::ROTATE_270;\n"
    "\t\t\tg_display.rot_matrix.setRotationZ270();\n"
    "\t\t}\n"
    "\t\tif (rotate) {\n"
    "\t\t\tfprintf(stderr, \"PPSSPP_ROTATE=%s: swapchain %ux%u, display %dx%d\\n\", rotate,\n"
    "\t\t\t\tswapChainExtent_.width, swapChainExtent_.height, g_display.pixel_xres, g_display.pixel_yres);\n"
    "\t\t}\n"
    "\t}\n\n"
)

with open(PATH) as f:
    src = f.read()

if src.count(ANCHOR) != 1:
    print(f"ERROR: expected one transform log anchor in {PATH}", file=sys.stderr)
    sys.exit(1)

src = src.replace(ANCHOR, NEW + ANCHOR)
if "#include <cstdio>\n" not in src:
    src = src.replace("#include <cstdlib>\n", "#include <cstdio>\n#include <cstdlib>\n", 1)

with open(PATH, "w") as f:
    f.write(src)
