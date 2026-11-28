#!/bin/sh
# Compiles homeassistant/esphome/lite-brite-entryway.yaml exactly as ESPHome
# Device Builder would, but against this checkout's component instead of
# GitHub main, with throwaway secrets. Runs inside the ESPHome image:
#
#   docker run --rm -v "$PWD:/repo:ro" --entrypoint sh ghcr.io/esphome/esphome:2026.11.0 /repo/tools/esphome_build.sh
#
# Mount a folder at /out to keep the firmware images.
set -e
work=/tmp/lite-brite-esphome
mkdir -p "$work"
# tr: a Windows checkout has CRLF line endings, which the sed patterns don't match.
tr -d '\r' < /repo/homeassistant/esphome/lite-brite-entryway.yaml |
  sed -e '/^  - source:$/,/^      path: firmware\/components$/c\  - source:\n      type: local\n      path: /repo/firmware/components' \
      -e 's/^    refresh: 0s$//' > "$work/lite-brite-entryway.yaml"
grep -q "path: /repo/firmware/components" "$work/lite-brite-entryway.yaml" || { echo "FAIL: couldn't point the YAML at the local component"; exit 1; }
cat > "$work/secrets.yaml" <<'EOF'
wifi_ssid: "ci-network"
wifi_password: "ci-password"
lite_brite_api_key: "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="
lite_brite_ota_password: "ci-ota"
mqtt_broker: "192.168.1.10"
lite_brite_mqtt_user: "lite-brite"
lite_brite_mqtt_password: "ci-mqtt"
EOF
cd "$work"
esphome config lite-brite-entryway.yaml > /dev/null
echo "PASS config validates"
esphome compile lite-brite-entryway.yaml
echo "PASS firmware compiles"
if [ -d /out ]; then
  cp .esphome/build/lite-brite-entryway/build/firmware.factory.bin .esphome/build/lite-brite-entryway/build/firmware.ota.bin /out/
  echo "firmware images copied to /out"
fi
