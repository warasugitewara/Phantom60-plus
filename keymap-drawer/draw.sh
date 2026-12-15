#!/bin/sh
# Draw the keymap picture (images/keymap.svg) from config/phantom60plus.keymap.
# Needs keymap-drawer:  pip install keymap-drawer==0.23.0
# Run from anywhere:    sh keymap-drawer/draw.sh
set -eu
cd "$(dirname "$0")/.."
keymap -c keymap-drawer/config.yaml parse -z config/phantom60plus.keymap -o keymap-drawer/phantom60plus.yaml
keymap -c keymap-drawer/config.yaml draw keymap-drawer/phantom60plus.yaml \
  -d boards/shields/phantom60plus/phantom60plus-layouts.dtsi \
  -o images/keymap.svg
echo "wrote images/keymap.svg"
