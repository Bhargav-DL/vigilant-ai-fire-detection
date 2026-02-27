# Jetson Orin Nano Setup Guide for Vigilant AI

This guide covers initial setup for running Vigilant (YOLO-based fire/smoke detection) on **NVIDIA Jetson Orin Nano Developer Kit**.

**Current recommended JetPack**: 6.x (as of 2026 – check for updates)

### Prerequisites
- Jetson Orin Nano Developer Kit
- microSD card ≥ 64 GB (Class 10/UHS-I recommended)
- USB keyboard, mouse, HDMI monitor (for first boot)
- Stable internet
- Power supply (included with dev kit)

### Step 1: Update Firmware (Important – Factory image may be old)
Jetson Orin Nano shipped with firmware incompatible with JetPack 6.x. Update first:

1. Download JetPack 5.1.3 SD card image: https://developer.nvidia.com/embedded/jetpack
2. Flash it to microSD using Balena Etcher or Raspberry Pi Imager
3. Insert SD → boot Jetson → complete first setup (language, user, etc.)
4. Run firmware update if prompted (or follow: https://www.jetson-ai-lab.com/initial_setup_jon.html)
5. Shut down → remove SD

### Step 2: Flash Latest JetPack SD Card Image
1. Download latest JetPack for Orin Nano (e.g. JetPack 6.x SD image):  
   https://developer.nvidia.com/embedded/jetpack-sdk-archive  
   (choose JetPack version → Jetson Orin Nano Developer Kit → SD Card Image)
2. Flash the .img or .zip to microSD card using Balena Etcher
3. Insert SD card into Jetson
4. Connect HDMI monitor, keyboard, mouse, Ethernet (or Wi-Fi later), power
5. Boot → follow on-screen setup (create username/password, connect to Wi-Fi)

### Step 3: Post-Install Setup (Terminal Commands)
Open terminal (Ctrl+Alt+T):

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install basic tools
sudo apt install python3-pip git curl nano -y

# Reboot
sudo reboot